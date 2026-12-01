# Certification Completion Goal Plan

Date: 2026-07-03

Purpose: define the next autonomous `/goal` loop after the Stage 18/19/21/23/24
certification push. The previous loop made the high proof stages sample-clean.
This loop should close older C0/C1 islands, rebuild Stage 20 combinatorics, and
make formal artifact certification robust enough to support Stage 29/30.

## Current Evidence

Main branch state when this plan was written:

- Branch: `feature/new`
- HEAD: `94c3a2787f8d68ff63c53ee11fe86afc3d10b62f`
- Recent full suite from prior implementation: `1246 passed, 6 skipped, 2 xpassed`

Live broad histogram from this session:

```text
stage 12: accepted=33/48 levels={'C0_shape_valid': 15, 'C1_answer_oracle': 15, 'C2_proof_leaf': 18} zero_or_missing_substages=[1, 2, 5, 6, 7]
stage 13: accepted=33/48 levels={'C2_proof_leaf': 33, 'C0_shape_valid': 15} zero_or_missing_substages=[11, 12, 13, 14, 16]
stage 14: accepted=30/48 levels={'C2_proof_leaf': 30, 'C0_shape_valid': 18} zero_or_missing_substages=[9, 10, 12, 13, 14, 16]
stage 15: accepted=48/54 levels={'C2_proof_leaf': 42, 'C0_shape_valid': 6, 'C1_answer_oracle': 6} zero_or_missing_substages=[5]
stage 16: accepted=38/54 levels={'C2_proof_leaf': 38, 'C1_answer_oracle': 3, 'C0_shape_valid': 13} zero_or_missing_substages=[3, 4, 6, 8]
stage 17: accepted=45/45 levels={'C2_proof_leaf': 45} zero_or_missing_substages=[]
stage 18: accepted=48/48 levels={'C2_proof_leaf': 42, 'C3_proof_assembly': 6} zero_or_missing_substages=[]
stage 19: accepted=54/54 levels={'C3_proof_assembly': 51, 'C2_proof_leaf': 3} zero_or_missing_substages=[]
stage 20: accepted=24/45 levels={'C1_answer_oracle': 21, 'C2_proof_leaf': 24} zero_or_missing_substages=[1, 5, 7, 11, 12, 13, 15]
stage 21: accepted=45/45 levels={'C2_proof_leaf': 42, 'C3_proof_assembly': 3} zero_or_missing_substages=[]
stage 22: accepted=36/36 levels={'C3_proof_assembly': 36} zero_or_missing_substages=[]
stage 23: accepted=36/36 levels={'C2_proof_leaf': 33, 'C3_proof_assembly': 3} zero_or_missing_substages=[]
stage 24: accepted=45/45 levels={'C3_proof_assembly': 39, 'C4_kernel_checked': 6} zero_or_missing_substages=[]
```

Subagent audits:

- Older Stage 12-16 audit: focused stage tests passed (`93 passed, 2 warnings`);
  found exact C0/C1 islands and recommended Stage 14, 13, 12, 15, 16 package order.
- Combinatorics audit: targeted tests passed (`9 passed, 2 warnings`);
  found Stage 20 is mostly a generic labeled shell and flagged a likely Stage 20.9
  partition bug (`n=9` odd/distinct partition answer reported `5`, brute count `8`).
- FE/formal audit: found biggest proof-theater risk is leaf binding. C3 requires
  verified check IDs, but some checks do not yet prove that the cited leaf payload
  is exactly the payload verified.
- Lean/Z3 audit: targeted formal-artifact gate passed (`21 passed, 2 warnings`);
  Stage 24.14/24.15 C4 path is real but fixture-sized. Stage 29/30 are absent.

## Non-Negotiable Rules

1. No trace gets promoted because it has the right prose shape.
2. A `verified_by:` line must resolve to a concrete verified check whose payload
   is bound to the leaf being certified.
3. C3 requires every assembled leaf to cite a verified solver result, branch
   certificate, external oracle check, or formal artifact.
4. Expected refutations must be explicit assumption-to-contradiction leaves.
   Ordinary refuted checks still poison the report.
5. Z3 and Lean remain offline generation/certification tools. Training data must
   contain compact trace DSL and artifact references, not solver transcripts.
6. Every new oracle needs at least one generated positive test and one falsifying
   negative test.
7. Do not raise policy requirements to make histograms look better. Fix the
   generators/oracles first, then tighten policy only after evidence exists.

## Package 0: Proof-Leaf Binding Hardening

Do this before expanding more stages. It prevents accidental C3 theater.

Problem:

- `proof_graph.py` requires `verified_by: L <- check_id`, but the verified
  check often only proves a global check ID exists. It may not bind `L` to the
  exact checked payload.

Files:

- `src/olympiad_data/certification/oracles/proof_graph.py`
- Domain oracles that return external checks:
  - `algebra.py`
  - `functional_equations.py`
  - `geometry.py`
  - `number_theory.py`
  - `combinatorics.py`
  - `formal_state.py`
- Tests:
  - `tests/certification/test_proof_assembly_c3.py`
  - domain oracle tests.

Implementation target:

- Add a common detail convention, for example:
  - `certifies_leaf=L1`
  - `payload_sha256=<hash>`
  - `certifies_kind=<kind>`
- `proof_graph` should accept external check references only when either:
  - the check explicitly binds the cited leaf ID, or
  - the check is documented as whole-trace singleton and the trace has exactly
    one assembled leaf of that check kind.
- Keep branch-exhaustive certificates local because they already bind by leaf ID
  in the `verified_by` line.

Negative tests:

- `L_fake` cites `geometry_coordinate_distance` while only `L_dist` was checked.
- Two leaves cite one singleton external check and both try to certify C3.
- A domain oracle emits a verified check without binding; proof graph must not
  accept it for multi-leaf C3.

Acceptance:

- Existing Stage 18/19/21/23/24 C2/C3/C4 samples still pass after their checks
  carry binding metadata.
- A mutation that swaps leaf IDs fails C3.

## Package 1: Stage 14 Functional Equation Closure

Priority: highest older-stage closure package.

Reason:

- FE semantics already exist in `functional_equations.py`, but several Stage 14
  expansion generators still emit prose-like domain/substitution lines.

Files:

- `src/olympiad_data/generators/algebra/olympiad_expansion.py`
- `src/olympiad_data/generators/algebra/functional_equation_strategy.py`
- `src/olympiad_data/certification/oracles/functional_equations.py`
- `tests/certification/test_functional_equation_oracles.py`
- `tests/generators/test_stage14_functional_equation_strategy.py`
- `tests/generators/test_stage12_14_olympiad_expansion.py`

Target substages:

- `14.1` partial parse failures.
- `14.9`, `14.10`, `14.12`, `14.13`, `14.14`, `14.16`.

Trace target:

```text
domain: finite={0,1,2}
codomain: finite={1,3,5}
claim: P_domain finite domain/codomain ledger
prove_leaf: fe_candidate candidate=f(x)=2x+1 equation=f(x+1)=f(x)+2 witness_set={0,1} boundary=finite_witness_only
substitute: x=0..1; depends={P_domain}
verified_by: L_fe <- fe_semantics
```

Add FE property validator:

```text
prove_leaf: fe_property id=P_inj property=injective domain=finite={0,1,2} codomain=finite={1,3,5} table={0->1,1->3,2->5}
verified_by: P_inj <- fe_property_semantics
use_property: property=injective source=P_inj
```

Positive tests:

- Finite candidate check.
- Exhaustive finite-domain candidate check.
- Injective finite table.
- Surjective finite table.
- Stage 14 generated samples reach C2.

Negative tests:

- Candidate fails one witness.
- Substitution leaves domain.
- Missing `boundary=finite_witness_only` for non-exhaustive witness set.
- Duplicate output marked injective.
- Missing codomain element marked surjective.
- Fake `status=certified` without real `fe_property_semantics`.

Acceptance:

- Stage 14 sampled histogram has no C0 for registered substages.
- Do not claim general infinite FE proof semantics unless the trace explicitly
  has an exhaustive finite domain or a Lean/formal artifact.

## Package 2: Stage 13 Inequality Expansion Closure

Reason:

- `13.11` to `13.14` and `13.16` are currently C0. They should mirror Stage 22
  exact leaf style rather than generic `execute:` text.

Files:

- `src/olympiad_data/generators/algebra/olympiad_expansion.py`
- `src/olympiad_data/generators/algebra/inequality_strategy.py`
- `src/olympiad_data/certification/oracles/algebra.py`
- `tests/certification/test_algebra_oracles.py`
- `tests/generators/test_stage13_inequality_strategy.py`
- `tests/generators/test_stage12_14_olympiad_expansion.py`

Target leaves:

- `inequality_gap`
- `equality_witness`
- `algebra_branch_coverage`
- `legal_transform`
- theorem precondition leaf where applicable.

Negative tests:

- Bad equality witness.
- Illegal multiply/divide by unknown sign.
- False gap value.
- Missing domain precondition.

Acceptance:

- Stage 13 sampled histogram has no C0.
- Legal-transform oracle refuses sign-unsafe transformations.

## Package 3: Stage 12 Algebra Strategy Closure

Reason:

- Stage 12 policy currently allows C1 for some substages, but several fail even
  C1 and some C1 accepted families should expose C2 leaves.

Target substages:

- C0: `12.1`, `12.2`, `12.5`, `12.6`, `12.7`.
- C1 but not C2: `12.3`, `12.4`, `12.8`, `12.11`, `12.15`.

Files:

- `src/olympiad_data/generators/algebra/algebraic_strategy.py` if present.
- `src/olympiad_data/generators/algebra/olympiad_expansion.py`
- `src/olympiad_data/certification/oracles/algebra.py`
- `tests/certification/test_algebra_oracles.py`
- `tests/generators/test_stage12_algebraic_strategy.py`

Implementation targets:

- Hidden factorization: exact identity expansion/factorization leaf.
- Substitution choice: substitution identity leaf with domain ledger.
- Vieta transform: root-sum/product recomputation leaf.
- Symmetric expression: elementary symmetric identity leaf.
- Parameter cases: branch coverage plus exact per-case result.
- Rationalization: conjugate multiplication leaf and denominator nonzero check.
- Polynomial root constraints: discriminant/root taxonomy leaf.
- Algebraic invariants: invariant transition check, not only answer parity.

Acceptance:

- Stage 12 sampled histogram has no C0.
- Promote C1 families to C2 only when proof-leaf evidence exists.

## Package 4: Stage 15 and Stage 20 Combinatorics

Reason:

- Stage 20 is the largest current coverage gap and is too generic.
- Stage 15 still has C0/C1 islands.
- A likely Stage 20.9 odd/distinct partition bug must be reproduced and fixed.

Files:

- `src/olympiad_data/generators/combinatorics/strategy.py`
- `src/olympiad_data/generators/combinatorics/deep_strategy.py`
- `src/olympiad_data/certification/oracles/combinatorics.py`
- `tests/certification/test_combinatorics_oracles.py`
- `tests/generators/test_stage15_combinatorics_strategy.py`
- `tests/generators/test_stage15_20_combinatorics_expansion.py`
- New targeted tests:
  - `tests/generators/test_stage20_burnside_polya.py`
  - `tests/generators/test_stage20_graph_coloring.py`
  - `tests/generators/test_stage20_generating_functions.py`
  - `tests/certification/test_stage20_combinatorics_oracles.py`

Stage 15 targets:

- `15.5` invariant strategy.
- `15.7` pigeonhole.
- `15.15` graph coloring.
- `15.16` tree/graph counts.
- `15.18` extremal construction witness.

Stage 20 packages:

1. Burnside/Polya:
   - cyclic necklaces,
   - dihedral bracelets,
   - explicit cycle-type colorings,
   - brute orbit enumeration for small `n`.

2. Catalan/reflection:
   - Dyck paths,
   - ballot paths,
   - parenthesizations,
   - triangulations,
   - DP/brute path enumeration for small `n`.

3. Graph/coloring/matching:
   - path/tree/cycle/complete graph colorings,
   - fixed-color constraints,
   - Hall subset checks for small bipartite graphs,
   - Prufer counts,
   - degree-sequence feasibility,
   - Turan witnesses,
   - small Ramsey brute checks.

4. Generating functions/partitions:
   - convolution coefficient oracle,
   - bounded weak compositions,
   - coin-change products,
   - `prod(1+x^i)`,
   - distinct/odd partition bijection checks.

5. Bijection/proof assembly:
   - `bijection_forward`,
   - `bijection_inverse`,
   - `check_inverse`,
   - finite-domain enumeration.

Edge weighting:

- `n=0`, `n=1`, `n=2`.
- prime vs composite cycle lengths.
- `colors=1`, `colors=2`.
- impossible graph degree sums.
- boundary cases at magnitude transitions.

Acceptance:

- Reproduce and fix the Stage 20.9 partition mismatch if still present.
- Stage 20 sampled histogram has no C0/C1 for substages intended as exact leaves.
- Stage 20.15 reaches C3 only through verified leaves plus proof graph.

## Package 5: Stage 16 Number Theory Closure

Reason:

- Stage 16 has several honest but narrow oracles. Some expected no-solution
  paths are poisoned by raw refuted Z3 instead of explicit expected-refutation
  semantics.

Files:

- `src/olympiad_data/generators/number_theory/advanced_strategy.py`
- `src/olympiad_data/generators/number_theory/theorem_families.py`
- `src/olympiad_data/certification/oracles/number_theory.py`
- `tests/certification/test_number_theory_oracles.py`
- `tests/generators/test_stage16_number_theory_strategy.py`
- `tests/generators/test_stage16_23_number_theory_expansion.py`

Target substages:

- `16.1` modular obstruction partial C0.
- `16.3` order modulo mostly C1.
- `16.4` infinite descent C0.
- `16.6` gcd normalization C0.
- `16.7` CRT incompatible path raw Z3 refuted.
- `16.8` bounding integer solutions C0.
- `16.9` non-coprime CRT incompatible path raw Z3 refuted.
- `16.15` sum-of-two-squares construction C0.
- `16.18` recognition distractors partial C0.

Implementation targets:

- Legendre/nonresidue leaf.
- Multiplicative order exact leaf.
- Descent measure / squarefree descent leaf.
- Linear Diophantine gcd leaf.
- Bounded search leaf.
- Sum-of-two-squares construction witness.
- Theorem distractor precondition rejection.
- Expected CRT incompatibility certificate.

Negative tests:

- Bad residue set.
- Bad gcd divisor.
- Wrong order.
- Non-decreasing descent.
- Wrong sum-of-squares witness.
- Incompatible CRT accepted without expected-refutation certificate.

Acceptance:

- Stage 16 sampled histogram has no C0 for intended certified substages.
- No raw solver `REFUTED` path certifies unless wrapped in explicit
  assumption-to-contradiction or incompatibility semantics.

## Package 6: Formal Artifact Schema v2 and Builder

Reason:

- Stage 24.14/24.15 C4 is real but fixture-sized. Stage 29/30 need a reproducible
  artifact path.

Files:

- `src/olympiad_data/certification/formal_artifacts.py`
- New `src/olympiad_data/certification/artifact_schema.py`
- New `src/olympiad_data/certification/artifact_builder.py`
- New `scripts/build_formal_artifact.py`
- `tests/certification/test_formal_artifacts.py`
- `tests/traces/test_z3_backend.py`
- `tests/curriculum/test_certified_sampler.py`
- `tests/datasets/test_certified_shard_manager.py`

Schema v2 requirements:

- schema version,
- artifact ID,
- backend,
- stage/substage/problem_type/generator identity,
- normalized statement hash,
- problem fingerprint,
- proof source hash,
- theorem/module/import metadata,
- toolchain versions,
- checker cwd/env summary,
- stdout/stderr or log digest,
- dependency hashes,
- status,
- checked provenance,
- portable command metadata.

Builder CLI:

- Runs Lean or Z3 offline.
- Emits canonical JSON.
- Emits or updates a manifest.
- Can verify existing artifacts without changing them.
- Does not run during training.

Acceptance:

- Existing v1 fixtures still validate or migrate cleanly.
- Bad problem fingerprint, proof hash, toolchain, dependency hash, and unchecked
  provenance all fail closed.
- Training certification consumes artifacts without invoking Lean/Z3.

## Package 7: Stage 29 Lean/Z3 Bridge

Reason:

- Stage 29 exists only in the roadmap note. It should become the formal bridge
  curriculum.

Substages:

29.1 Z3 arithmetic leaf artifact
29.2 Z3 branch artifact
29.3 Z3 contradiction artifact
29.4 Lean statement parse artifact
29.5 Lean theorem skeleton artifact
29.6 Lean checked proof reference
29.7 cross-oracle proof graph with Lean leaf
29.8 autoformalization rejection cases
29.9 formal artifact provenance manifest
29.10 C4 proof assembly

Files:

- `src/olympiad_data/curriculum/stages.py`
- New `src/olympiad_data/generators/formal_bridge.py`
- `src/olympiad_data/certification/policy.py`
- Formal artifact modules/tests.

Acceptance:

- `GeneratorRegistry.for_stage("29.x")` is nonempty for all 29.1-29.10.
- Z3 substages certify via offline artifacts, not live training-time solver calls.
- Lean checked proof reference reaches C4.
- Rejection cases do not certify.
- Policy does not default Stage 29 to C0.

## Package 8: Stage 30 IMO-Lite Certified Proofs

Reason:

- Current Stage 24.15 is C4-backed by tiny formal fixtures. Stage 30 should be
  the honest IMO-lite target and must not become toy-leaf theater.

Substages:

30.1 algebra IMO-lite
30.2 inequality IMO-lite
30.3 FE IMO-lite
30.4 geometry IMO-lite
30.5 NT IMO-lite
30.6 combinatorics IMO-lite
30.7 two-domain IMO-lite
30.8 three-domain IMO-lite
30.9 contradiction-heavy IMO-lite
30.10 construction-heavy IMO-lite
30.11 proof-repair IMO-lite
30.12 full mixed IMO-lite trace

Acceptance:

- C3 minimum.
- C4 preferred where Lean-backed.
- Every assembled leaf resolves to solver/external/formal artifact certificate.
- Prose-only leaf tests fail.
- Keep traces high-SNR and compact; no solver transcripts in training text.

## Required Verification Gates

Before implementation:

```bash
git status --short --branch
PYTHONPATH=src .venv/bin/python - <<'PY'
from collections import Counter
import random
import olympiad_data.generators  # noqa: F401
from olympiad_data.certification import build_certification_report
from olympiad_data.generators.registry import GeneratorRegistry

ranges = [(12,1,16),(13,1,16),(14,1,16),(15,1,18),(16,1,18),(20,1,15),(29,1,10),(30,1,12)]
for st,a,b in ranges:
    c=Counter(); accepted=0; total=0; zero=[]
    for sub in range(a,b+1):
        names=GeneratorRegistry.for_stage(f'{st}.{sub}', instantiate=False)
        if not names:
            zero.append(sub); continue
        gen=GeneratorRegistry.get(names[0])
        sub_acc=0
        for seed in range(3):
            r=build_certification_report(gen.generate(_rng=random.Random(seed)), policy='olympiad_certified')
            total += 1
            accepted += int(r.accepted)
            sub_acc += int(r.accepted)
            c[r.achieved_level.value] += 1
        if sub_acc == 0:
            zero.append(sub)
    print(f'stage {st}: accepted={accepted}/{total} levels={dict(c)} zero_or_missing_substages={zero}')
PY
```

Targeted tests by package:

```bash
PYTHONPATH=src .venv/bin/python -m pytest -q \
  tests/certification/test_algebra_oracles.py \
  tests/certification/test_functional_equation_oracles.py \
  tests/certification/test_combinatorics_oracles.py \
  tests/certification/test_number_theory_oracles.py \
  tests/certification/test_formal_state_oracles.py \
  tests/certification/test_formal_artifacts.py \
  tests/certification/test_proof_assembly_c3.py
```

```bash
PYTHONPATH=src .venv/bin/python -m pytest -q \
  tests/generators/test_stage12_algebraic_strategy.py \
  tests/generators/test_stage12_14_olympiad_expansion.py \
  tests/generators/test_stage13_inequality_strategy.py \
  tests/generators/test_stage14_functional_equation_strategy.py \
  tests/generators/test_stage15_combinatorics_strategy.py \
  tests/generators/test_stage15_20_combinatorics_expansion.py \
  tests/generators/test_stage16_number_theory_strategy.py \
  tests/generators/test_stage16_23_number_theory_expansion.py \
  tests/generators/test_stage17_24_capstone_expansion.py
```

Formal artifact / certified data gates:

```bash
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src .venv/bin/python -m pytest -q -p no:cacheprovider \
  tests/certification/test_formal_artifacts.py \
  tests/traces/test_z3_backend.py \
  tests/curriculum/test_certified_sampler.py \
  tests/datasets/test_certified_shard_manager.py
```

Final gates:

```bash
git diff --check
PYTHONPATH=src .venv/bin/python -m pytest -q
git status --short --branch
```

## Suggested Next Goal Prompt

```text
/goal Thoroughly implement Ai-notes/07-03-2026/Certification-Completion-Goal/PLAN.md.

Use subagents for independent packages, but keep implementation ownership in
the main thread unless a subagent has a disjoint write scope. Start from live
histograms and do not trust memory.

Priority order:
1. Proof-leaf binding hardening.
2. Stage 14 FE closure.
3. Stage 13 inequality closure.
4. Stage 12 algebra closure.
5. Stage 15/20 combinatorics rebuild, including reproducing/fixing the 20.9
   partition mismatch if present.
6. Stage 16 number-theory closure.
7. Formal artifact schema v2 and offline builder.
8. Stage 29 Lean/Z3 bridge.
9. Stage 30 IMO-lite certified proofs.

For each oracle or validator:
- add positive generated-sample tests,
- add falsifying negative tests,
- prevent prose-only or shape-only certification,
- run targeted pytest,
- rerun the relevant stage histogram.

Do not certify Stage 29/30 or any IMO-lite trace by stitching toy leaves unless
the semantics match the stated proof. Lean/Z3 are offline certification tools,
not training-time dependencies. Commit and push only after targeted gates,
full pytest, and git diff checks pass. Report exact commands and remaining
quarantined surfaces.
```

## Expected End State

This next loop is ambitious. Completion is achieved only if:

- Stage 12-16 sampled C0/C1 islands are either certified with exact semantics
  or explicitly quarantined with tests documenting why.
- Stage 20 is no longer a generic labeled shell; key combinatorics topics have
  exact/brute-force oracles and negative tests.
- Proof graph C3 cannot be fooled by a leaf citing a verified check for a
  different payload.
- Formal artifacts have a reproducible builder path and durable schema.
- Stage 29 exists as a registered formal bridge curriculum.
- Stage 30 either exists with honest C3/C4 certification or remains explicitly
  deferred with a written reason and no fake green status.

