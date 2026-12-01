# Trace family: `formal_artifacts` (band 29)

Status: new family (Spec 03 stage building, W-P28, 2026-10-08). Every lane is `none`; the file holds no lane block and no record. Lint: see §11.

Op lanes: migrated (Spec 03 STYLE §8.5, W-P28, 2026-10-08). The file has no lane block, so it has no raw lane.

Spec: [Spec 02](../../../02-track-b-curriculum-and-rl.md), [Spec 03](../../../03-tool-program-compiler.md). Contract: [STYLE.md](../STYLE.md). Author: W-P28. Measured at 94d1225 plus this change, seeds 1-400, difficulty 1.0. Lean `v4.31.0` with Mathlib on the 3070 through `scripts/trace_design/lean_check.sh`.

A **trace family** is a set of substages whose tool record has the same shape up
to parameters. This file is checked by
`./.venv/bin/python scripts/trace_design/lint_records.py <this file>`.

**Result.** Band 29 is 10 substages of `formal_bridge.py`, one lane each. Every
draw prints one of one or two fixed "artifacts" (a theorem name, a statement, a
backend) and answers the artifact's status label, `artifact: claim verified` or
`artifact: claim refuted`. No lane has a tool record: the label is decided by the
theorem name the question prints, and in three stages the label `refuted` sits
on a statement that is true. The known defect (CLAUDE.md, "Band 29 cannot be
fixed by a rewrite") holds at this commit: 5 stages have one fixture, 5 have
two.

## 1. Substages covered

| id | generator | lane | fixtures | answers (seeds 1-400) |
|---|---|---|---|---|
| 29.1 | `z3_arithmetic_leaf_artifact_29_1` | `z3_arithmetic_leaf_artifact` | 2 | verified 209, refuted 191 |
| 29.2 | `z3_branch_artifact_29_2` | `z3_branch_artifact` | 2 | verified 209, refuted 191 |
| 29.3 | `z3_contradiction_artifact_29_3` | `z3_contradiction_artifact` | 2 | refuted 209, verified 191 |
| 29.4 | `lean_statement_parse_artifact_29_4` | `lean_statement_parse_artifact` | 1 | verified 400 |
| 29.5 | `lean_theorem_skeleton_artifact_29_5` | `lean_theorem_skeleton_artifact` | 1 | verified 400 |
| 29.6 | `lean_checked_proof_reference_29_6` | `lean_checked_proof_reference` | 1 | verified 400 |
| 29.7 | `cross_oracle_lean_leaf_29_7` | `cross_oracle_lean_leaf` | 1 | verified 400 |
| 29.8 | `autoformalization_rejection_artifact_29_8` | `autoformalization_rejection_artifact` | 2 | refuted 209, verified 191 |
| 29.9 | `formal_artifact_manifest_29_9` | `formal_artifact_manifest` | 2 | verified 209, refuted 191 |
| 29.10 | `c4_proof_assembly_29_10` | `c4_proof_assembly` | 1 | verified 400 |

Coverage (every lane of the module over seeds 1-400; census
`ignored/spec03/w-p28/census.md`, measurements
`ignored/spec03/w-p28/logs/measure.txt`):

```coverage
module: formal_bridge.py
stages: 29.1 29.2 29.3 29.4 29.5 29.6 29.7 29.8 29.9 29.10
stage | lane | tool | status | note
29.1 | z3_arithmetic_leaf_artifact | lean | none | the answer is a fixture's status label (`artifact: claim verified` / `refuted`), drawn from 2 fixtures, 209/191; the theorem name in the question (`crt_compatibility` or `crt_compatibility_refuted`) decides the label 1:1; the refuted label sits on a true statement (`x == 0 mod 4 and x == 1 mod 2 is unsatisfiable`, checked in §4) (§8 B-1)
29.2 | z3_branch_artifact | lean | none | the answer is a fixture's status label (`artifact: claim verified` / `refuted`), drawn from 2 fixtures, 209/191; the theorem name (`modular_branch_exhaustive`, `…_gap`) decides the label 1:1; the refuted label sits on a true statement (`residue branches 0,1,2 leave class 3 uncovered modulo 4`, checked in §4) (§8 B-1)
29.3 | z3_contradiction_artifact | lean | none | the answer is a fixture's status label (`artifact: claim verified` / `refuted`), drawn from 2 fixtures, 209/191; the theorem name (`simple_graph_degree_refutation`, `…_existence`) decides the label 1:1; the refuted label sits on a true statement (`a 3-vertex simple 3-regular graph is impossible`, checked in §4) (§8 B-1)
29.4 | lean_statement_parse_artifact | lean | none | the answer is a fixture's status label (`artifact: claim verified` / `refuted`), drawn from 1 fixture; one statement, `theorem add_zero_cert (n : Nat) : n + 0 = n`, and one answer, `artifact: claim verified`, in 400/400 draws (§8 B-1)
29.5 | lean_theorem_skeleton_artifact | lean | none | the answer is a fixture's status label (`artifact: claim verified` / `refuted`), drawn from 1 fixture; one statement with its proof term, `… := Nat.add_zero n`, and one answer in 400/400 draws (§8 B-1)
29.6 | lean_checked_proof_reference | lean | none | the answer is a fixture's status label (`artifact: claim verified` / `refuted`), drawn from 1 fixture; as 29.5: one statement, one answer in 400/400 draws (§8 B-1)
29.7 | cross_oracle_lean_leaf | lean | none | the answer is a fixture's status label (`artifact: claim verified` / `refuted`), drawn from 1 fixture; the claim is about the pipeline (`a Lean checked equality leaf can close one proof-graph dependency`), not mathematics; one answer in 400/400 draws (§8 B-1)
29.8 | autoformalization_rejection_artifact | lean | none | the answer is a fixture's status label (`artifact: claim verified` / `refuted`), drawn from 2 fixtures, 209/191; the claim is about the pipeline (`a malformed regular graph claim is rejected by the formal artifact builder`); the theorem name (`…_rejection`, `…_acceptance`) decides the label 1:1 (§8 B-1)
29.9 | formal_artifact_manifest | lean | none | the answer is a fixture's status label (`artifact: claim verified` / `refuted`), drawn from 2 fixtures, 209/191; the claim is about a manifest file (`artifact manifest records path hash backend status and provenance`); the theorem name (`…_manifest`, `…_conflict`) decides the label 1:1 (§8 B-1)
29.10 | c4_proof_assembly | lean | none | the answer is a fixture's status label (`artifact: claim verified` / `refuted`), drawn from 1 fixture; the claim is about the pipeline (`a Lean checked artifact promotes the assembled proof trace to C4`); one answer in 400/400 draws (§8 B-1)
```

## 2. Tool

`lean` would be the tool (STYLE §6.1: bands 9-30). No lane has a record (§1,
the rows).

## 3. Current DSL record

`./.venv/bin/python scripts/trace_design/sample_stage.py 29.1 --seeds 1`, 265
tokens:

```text
Use the pinned Z3 artifact for Z3 Arithmetic Leaf Artifact to close the domain precondition ledger. Data: formal_id=29.1; theorem=crt_compatibility; statement=x == 1 mod 6 and x == 7 mod 10 is satisfiable.
<|S|>
<|0|> given: backend=z3; formal_id=29.1; source=Z3
<|1|> goal: certify(artifact); live_solver_run=false
<|2|> use: artifact_provenance{fingerprint,artifact_hash,toolchain}
<|3|> recognize: proof_leaf=declared; family=z3_arithmetic_leaf; artifact_proof=offline_manifest
<|4|> claim: P0 := stmt[crt_compatibility]
<|5|> lemma: L0 theorem=crt_compatibility backend=z3
<|6|> depends_on: L0 <- {P0}
<|7|> assemble: target <- {L0}
<|8|> check: deps={L0}; branches_exhaustive=single
<|9|> answer: artifact: claim verified
<|0|> formal_artifact: backend=z3; status=verified
<|/S|>
<|A|>
artifact: claim verified
<|/A|>
```

## 4. Instance and IR

Each stage reads one or two JSON fixtures; the question prints the fixture's
theorem name and statement. The theorem name maps 1:1 to the label in every
two-fixture stage (`…_refuted`, `…_gap`, `…_refutation`, `…_rejection`,
`…_conflict` against the other name), 400/400 draws.

The three Z3 stages print a statement that is true on the draws labelled
`refuted`. Kernel-checked on the 3070
(`ignored/spec03/w-p28/lean/none_ok.lean`, output
`ignored/spec03/w-p28/logs/lean_none_ok.txt`, every theorem checks):

```text
theorem s291 : ¬ ∃ x : ℤ, x % 4 = 0 ∧ x % 2 = 1 := by …                 -- 29.1 "… is unsatisfiable"
theorem s292 : ∃ n : ℕ, n % 4 ∉ ({0, 1, 2} : Finset ℕ) := ⟨3, by decide⟩  -- 29.2 "… leave class 3 uncovered"
theorem s293 (G : SimpleGraph (Fin 3)) [DecidableRel G.Adj] : ¬ G.IsRegularOfDegree 3 := by …  -- 29.3 "… is impossible"
```

So `claim refuted` there means that the solver refuted the satisfiability
query behind the claim, not the claim the question prints; the question does
not say which.

## 5. Tool records

None.

## 6. Contract check

Not applicable: no lane has a record.

## 7. Phrase classes

None.

## 8. Beside-stage requirements

| id | requirement for the sibling stage | evidence | blocks? |
|---|---|---|---|
| B-1 | 29.1-29.10: generate the claim (many instances: drawn moduli, residue branches, graph orders and degrees), ask a verdict on the claim the question prints, and answer it with a truth value of that claim; do not print a theorem name that encodes the verdict; drop the pipeline and manifest claims (29.7, 29.9, 29.10) from a mathematics stage | 1 fixture in 5 stages and 2 in 5; the theorem name decides the label in 400/400 draws; `refuted` on a true statement in 29.1-29.3 (§4) | yes |

## 9. Conventions

None.

## 10. Open questions for the maintainer

- The band is a known defect (CLAUDE.md). A Lean sibling of 29.1-29.3 is
  possible (§4 states and checks the three claims); it needs a generator that
  draws claims, which R1 does not let this change write.

## 11. Not verified

- Lint: as band 28 (proof-assembly.md §11); this file has coverage rows only.
- The `none` rows rest on `tools/census.py` and `tools/measure.py` over seeds
  1-400 and on one kernel run (§4). Seeds past 400 were not drawn; the fixture
  count per stage is the generator's (one or two JSON fixtures), not a sample.
