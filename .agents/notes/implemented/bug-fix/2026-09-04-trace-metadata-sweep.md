# Agent Note: Traces stop naming their generator, oracle, stage index and lane

Status: implemented

## Problem

The maintainer, 2026-09-04, after the 80.7 family tag: "We need to see if we're
leaving any more tags like that in. We've already made two or three passes at
this, and clearly, we're still missing some." And: "We've already written
multiple detectors for this, and we keep missing them. I think what it
actually needs is an eyeball pass."

A metadata tag is any trace token that names the machinery that produced the
trace rather than the mathematics in it: a registry name (`verified_measure_80_7`),
a stage index (`family=geo_incidence_on_circle_27_2`), an oracle
(`verified_by: L_geo <- verified_geometry_predicates`), a lane
(`case: geometry_58_1/standard`), a fixture path plus its SHA-256, or a
constant line whose only content is one of those. Under the pretraining
contract the question fixes the trace shape and the derivation produces the
values; a tag is a third thing. It is a per-stage handle the model can key a
whole stage's behaviour off, and on band 27 the handle selected the answer
(`geo_menelaus_27_10` gives −1, `geo_ceva_27_10` gives 1).

Naming the technique is not a tag. `route: am_gm`, `use: ptolemy(ABCD)`,
`recognize: strategy=vieta_jumping` are correct under the contract and were
left alone. The line between the two is whether the token names a step the
model has to take or a thing the pipeline knows about itself.

### How the list was built

Three passes ran in parallel, then merged.

- Two eyeball agents read every stage of a 1,102-stage dump (4 draws each,
  bands 2 to 85) in full and filed 1,070 findings under
  identity / machinery / ceremony, per (stage, line pattern).
- `scripts/audit_trace_metadata.py` (new, kept) scans formatted traces per
  stage and buckets hits: identity (registry name, class name, stage index,
  `cert_payload` labels, hex digests), technique (op names, `problem_type`;
  not a defect), vocabulary (certify / oracle / verified_by / declared /
  family= / manifest / artifact / lane / seed), identifier, constant lines.
  The identity bucket needs an `a`–`f` in a hex hit so carry masks
  (`C:01111000`) do not count.
- The detector's baseline flagged 389 stages for identity. Most were route
  names. After the fixes it flags 100, all of them technique names, answer
  labels (`answer: covariance=−11/9`), the 84.8 manifest digests (the digest
  comparison IS the instance), band 57 (retired) and 27.15.

## Decision

### Envelopes rebuilt

**Bands 71 to 84** (`verified_goal_breadth.py`, 121 stages). Was eight
constant lines around the derivation. Now:

```
given: <surface>            (or `given: P0` on the six echo-free stages)
goal: <what the checks compute>     e.g. goal: E[X]
route: <op names, deduped>          e.g. route: total_expectation
<derivation>
check: recompute
answer: ...
```

`claim: P0 …`, `prove_leaf: L_x verified_<family>_<stage>`,
`verified_by: L_x <- verified_<family>_exact`, `lemma:` and
`case: standard` are gone. `render_goal` and `render_route` in
`verified_goal_steps.py` build the two header lines from the registered
renderers, so a new op gets its goal text where its renderer lives.

**Bands 58 to 62** (`verified_goal.py`, 55 stages). Same shape. Each leaf
renderer registration now carries a mandatory `goal=` (`renders(*ops, goal=)`
in `verified_goal_leaf_steps.py`; 30 registrations across the five
`_leaf_steps_*` files, e.g. `det → det(A,B,C)`, `crt2 → x mod m₁m₂`,
`burnside → |X/G|`). The registration rejects a goal that contains
`verified`, `certify` or a stage-index pattern. Assemblies keep
`depends_on:` / `assemble:` / `check: deps=…` because that is the proof
structure; per-leaf `prove_leaf: L_x <op>` names the technique, not the
oracle.

The C3 certificate that `verified_by:` used to carry now travels off-trace:
`cert_payload["leaf_certificates"] = {leaf_id: check_id}`, and
`oracles/proof_graph.py::_merge_payload_certificates` reads it when the trace
has no certificate line. Certification is unchanged (the suite's
58 to 62 oracle tests pass).

**`case:` only when it says something.** `_CASE_TYPES` has six lanes, but the
edge lanes are reachable only by explicit `problem_type`; every training draw
is `standard`. `case: standard` was a constant line on ~180 stages. Both
envelopes now emit `case:` only for a non-standard lane.

### Tags removed elsewhere

| where | before | after |
|---|---|---|
| band 27 (`proof_machinery_b3b.py`, `_descent_geo.py`) | `prove_leaf: L_inc verified_goal family=geo_incidence_on_circle_27_2` (the family token selected the verdict on 5 stages) | `prove_leaf: L_inc`, `check: recompute L_inc`; `verified_by:` dropped |
| bands 24 to 28, 30 (`proof_machinery{,_b3a}.py`, `imo_lite_stage30.py`) | `recognize: proof_leaf=declared; family=<generator family>` | `recognize: proof_leaf=declared` (the validator key that drives proof-assembly certification; band 30's policy test forbids `strategy=`) |
| 27.x induction | `recognize: family=weak_induction` | `recognize: strategy=weak_induction` |
| band 20 (`deep_strategy.py`) | `given: family=…; n=…`, `goal: certify_R(3,3)`, plus two constant lines `check_overcount: small_case_formula_oracle=audited` / `construct: witness_or_deficient_subset=recorded_on_claim` | `given: n=…, colors=…`, a per-stage `_GOALS_20` goal (`n!`, `|X/G|`, `χ(C_n,k)`, `R(3,3)`, …), the two constant lines gone |
| band 21 (`synthesis_deep.py`) | `normalize: convention=directed_angle_mod_180` on every stage | only on the 16 theorems that measure an angle (`_ANGLE_THEOREMS`, measured, not guessed) |
| 11.17 / 11.18 / 11.19 | `given: complex_plane_payload`, `goal: <problem_type>`, `use: coordinate_set_notation_bridge` (registry names, which were also registered as geometry theorem keys) | `given: P0`, `goal: <quantity>` (`d(A,B)`, `conj(z)`, `Mv`, …), `use: <rule key>` (`distance_formula`, `complex_conjugate`, `matrix_vector_product`, … 26 keys, per-type `_HEADERS` dict in each file); the rule keys replace the three registry names in `traces/geometry.py::SUPPORTED_GEOMETRY_THEOREM_KEYS`. Every problem type certifies (296 draws) |
| 14.x FE strategy | `route: domain_gap_reject`, `zero_solution_degeneracy`, `affine_degeneracy_branch` (the route named the verdict) | `domain_gap`, `zero_solution`, `affine_degeneracy` |
| 84.8 | `artifact_84_8` (stage index inside the instance) | `artifact_NNN`, drawn |
| 24.4 | `goal: expand(statement); certify rewrite_chain(target)` | `goal: expand(statement)` |
| 28.14 / 28.15 / 29.x | `formal_artifact: path=<repo path>; sha256=<64 hex>; backend=…; status=…` | `formal_artifact: backend=lean4; status=verified`; path and SHA-256 ride on `cert_payload["formal_artifacts"]`, which `certification/formal_artifacts.py` reads first |

The band 29 `recognize: proof_leaf=declared; family=z3_arithmetic_leaf;
artifact_proof=offline_manifest` line was changed and then reverted: the
fixtures pin `problem_fingerprint`, a hash of every trace line except the
`formal_artifact:` ones, and band 29's policy forbids `strategy=`. Moving the
artifact reference off-trace was possible only because that line is excluded
from the fingerprint.

### Left in, on purpose, for the maintainer's ruling

- **Bands 18 to 30 `verified_by: L <- <oracle>` and `prove_leaf: <ID> <leaf_kind>`** (86
  stages, ~90 sites in 10 files). The C3 oracles parse these lines to bind a
  leaf to its recompute check. The 58 to 62 fix shows the shape of the change
  (payload certificates plus a merge in `proof_graph.py`), but doing it for
  every band-18-to-30 oracle is a design change over consumed data.
  27.15 is one of them.
- **Band 29** entirely: fixture-backed, fingerprint-hashed, structurally
  broken (see the band-29 ruling).
- **Band 57**: retired, dead code.
- **`given: P0` on echo-free stages and 11.17 to 11.19.** The grammar requires
  a `given:` line and the data is in the question. Stating the instance means
  threading values through 15 builders on 11.17 alone.
- **`check: recompute`** on 58 to 62 and 71 to 84: the grammar requires a
  check line, and the recompute is real (the oracle does it), so the line is
  honest even though it is constant.
- **`goal: certify …`** wording on 26.14, 27.10, 30.7, 30.8, 40.11: the verb
  is oracle-speak but the object is the mathematics.
- **13.16 / 14.16 / 16.18** goal lines print the menu the question offers.
  The question discloses the menu, so the trace shape is fixed by the
  question. Correct under the contract.
- **16.6** `check: prove_leaf: linear_diophantine_gcd … verdict=no_solution`
  and **21.4 / 21.15** `route: theorem_gate … not_collinear_auxiliary_failure=false`:
  oracle records inside check lines, verdict already derived above them.
  Consumed bands; ceremony, not identity.
- **34.20** `route: contradiction(v2_parity)` is v_2, the 2-adic valuation,
  not a version tag. Detector false positive.

### Side findings, not metadata, filed on the deferred queue (D-21)

21.3 states PA in `given:` and asks for PA; 19.13 states angle_C in `claim:`
and asks for it; 19.9 derives `160+20=180` with 20 appearing from nowhere;
80.6 image leak; 84.9 undisclosed g∘f; 46.4 trace shape not fixed by the
question; 43.2 draw 3 skips a_4; 48.3 mixes U+2212 in the body with ASCII in
the answer. Notation: 23.3 / 35.2 / 24.15 print Python literals, 77.1
`round_half_up(…, dp=2)`, 73.5 `False`.

## Alternatives considered

- **Detector only.** Proposed first; the maintainer rejected it because three
  detector passes had already missed the 80.7 tag. The eyeball pass found
  the band 27 verdict-selecting family token and the 28.14 stale
  `stage24_14` path, neither of which any detector keyed on.
- **Keep `verified_by:` in 58 to 62 and only strip the family suffix.**
  Rejected: the oracle name is the tag. The payload certificate keeps C3
  without the line.
- **`recognize: strategy=proof_assembly`** for bands 24 to 30. Tried;
  band 30's policy test forbids `strategy=` and `cue=` in the trace, and
  `proof_leaf=declared` already maps to the same validator key.
- **Drop `case:` entirely.** Rejected: the five edge lanes are real regimes
  when a caller asks for them. Emitting the line only then keeps the
  information without the constant.
- **A two-line header (`given:`, `goal:`) on 11.17 to 11.19.** Tried;
  stage 11 certifies through the geometry trace contract, which requires a
  `use:` line with a registered theorem key. `use: <problem_type>` would
  repeat the goal token for token and would need 37 keys with no meaning
  outside these files, so each type names the rule it applies instead, and
  the keys that collide with precondition checkers written for the
  synthetic stages (`circle_standard_form`, `coordinate_transform`) got
  bridge-specific names (`circle_equation`, `polar_conversion`).

## Consequences

- Every stage in 58 to 62 and 71 to 84 changes shape, including the consumed
  ones behind the 80.7 frontier; their review samples come from the new
  envelope. The live box stays on `fbfee83` until the maintainer reviews.
- Token ceiling after the change (`scripts/audit_token_budget.py`): bands 11
  to 84 at 120 draws, 0 over 512, worst 34.17/34.18 at 500; bands 58 to 84 at
  200 draws, 0 over, worst 69.7 at 463.
- Detector identity bucket: 389 stages → 100, all technique names, answer
  labels, 84.8 digests, band 57, 27.15.
- Gates: `tests/generators/test_stage58_62_verified_goal.py` (new scaffold,
  no `verified_by`/`verified_goal`/`family=`/stage index in the trace),
  `test_verified_goal_breadth_instance_space.py` (body between `route:` and
  `check:`), `test_stage21_geometry_synthesis_deep.py` (convention line iff
  the theorem is in `_ANGLE_THEOREMS`), `test_stage29_formal_bridge.py` and
  `test_formal_artifacts.py` (artifact reference from the payload; a tampered
  payload SHA-256 is refuted), the three `test_stage11_*_bridge.py` files
  (rule key per problem type, no registry name in the trace),
  `tests/certification/test_certifier.py` (11.19 still certifies),
  `test_stage15_20_combinatorics_expansion.py` (band 20 floor 9 → 7),
  `test_stage74_6_dp_cells.py`. Full `tests/generators tests/certification
  tests/traces tests/datasets` at the uncommitted tree on top of `fbfee83`:
  4,891 passed, 1 xfailed.
- `scripts/audit_trace_metadata.py` stays as the third detector. It does not
  replace an eyeball pass; it measures the residual after one.
