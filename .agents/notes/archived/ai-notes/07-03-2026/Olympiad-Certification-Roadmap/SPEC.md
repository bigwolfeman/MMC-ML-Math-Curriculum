# Olympiad Certification Roadmap Spec

Date: 2026-07-03

Purpose: define the next certification-focused build loop before adding more
high-difficulty traces. The goal is not to make more traces appear green. The
goal is to prevent poisoned data by ensuring every accepted trace has an
independent certificate appropriate to the math being taught.

## Current Live State

Measured with:

```bash
PYTHONPATH=src .venv/bin/python - <<'PY'
from collections import Counter
from olympiad_data.certification import build_certification_report
from olympiad_data.generators.registry import GeneratorRegistry

ranges = [(12,1,16),(13,1,16),(14,1,16),(15,1,18),(16,1,18),(17,1,15),(18,1,16),(19,1,18),(20,1,15),(21,1,15),(22,1,12),(23,1,12),(24,1,15)]
for st,a,b in ranges:
    c=Counter(); accepted=0; total=0; zero=[]
    for sub in range(a,b+1):
        names=GeneratorRegistry.for_stage(f'{st}.{sub}', instantiate=False)
        if not names:
            zero.append(sub); continue
        gen=GeneratorRegistry.get(names[0])
        sub_acc=0
        for seed in range(3):
            r=build_certification_report(gen.generate(seed=seed), policy='olympiad_certified')
            total += 1
            accepted += int(r.accepted)
            sub_acc += int(r.accepted)
            c[r.achieved_level.value] += 1
        if sub_acc == 0:
            zero.append(sub)
    print(f'stage {st}: accepted={accepted}/{total} levels={dict(c)} zero_or_missing_substages={zero}')
PY
```

Result:

```text
stage 12: accepted=33/48 levels={'C0_shape_valid': 15, 'C1_answer_oracle': 15, 'C2_proof_leaf': 18} zero_or_missing_substages=[1, 2, 5, 6, 7]
stage 13: accepted=33/48 levels={'C2_proof_leaf': 33, 'C0_shape_valid': 15} zero_or_missing_substages=[11, 12, 13, 14, 16]
stage 14: accepted=30/48 levels={'C2_proof_leaf': 30, 'C0_shape_valid': 18} zero_or_missing_substages=[9, 10, 12, 13, 14, 16]
stage 15: accepted=49/54 levels={'C2_proof_leaf': 43, 'C0_shape_valid': 5, 'C1_answer_oracle': 6} zero_or_missing_substages=[5]
stage 16: accepted=24/54 levels={'C2_proof_leaf': 24, 'C1_answer_oracle': 5, 'C0_shape_valid': 25} zero_or_missing_substages=[4, 5, 6, 8, 11, 14, 16, 18]
stage 17: accepted=45/45 levels={'C2_proof_leaf': 45} zero_or_missing_substages=[]
stage 18: accepted=6/48 levels={'C0_shape_valid': 42, 'C2_proof_leaf': 6} zero_or_missing_substages=[1, 2, 3, 4, 6, 7, 8, 9, 11, 12, 13, 14, 15, 16]
stage 19: accepted=3/54 levels={'C1_answer_oracle': 9, 'C2_proof_leaf': 3, 'C0_shape_valid': 42} zero_or_missing_substages=[1, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18]
stage 20: accepted=24/45 levels={'C1_answer_oracle': 21, 'C2_proof_leaf': 24} zero_or_missing_substages=[1, 5, 7, 11, 12, 13, 15]
stage 21: accepted=3/45 levels={'C0_shape_valid': 39, 'C1_answer_oracle': 3, 'C2_proof_leaf': 3} zero_or_missing_substages=[1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 13, 14, 15]
stage 22: accepted=36/36 levels={'C3_proof_assembly': 36} zero_or_missing_substages=[]
stage 23: accepted=18/36 levels={'C0_shape_valid': 14, 'C2_proof_leaf': 19, 'C1_answer_oracle': 3} zero_or_missing_substages=[1, 7, 8, 9, 11, 12]
stage 24: accepted=21/45 levels={'C0_shape_valid': 24, 'C3_proof_assembly': 21} zero_or_missing_substages=[1, 2, 3, 10, 12, 13, 14, 15]
```

Interpretation:

- Stage 17 and Stage 22 are now the reference pattern for certified high-SNR
  traces.
- Stage 24 has a certified subset but is intentionally quarantining the parts
  that still lack real proof semantics.
- Stage 18, 19, 21, and the uncertified parts of 23 and 24 are the next major
  trust-depth deficits.
- Earlier Stages 12-16 and 20 still have partial coverage gaps. These matter,
  but they are lower priority than the proof-stage validator gap because their
  traces are less likely to masquerade as full proofs.

## Non-Negotiable Rules

1. No trace is accepted because it has the right prose shape.
2. No generator adds `verified_by:` unless a certifier can independently
   resolve that reference to a verified check.
3. Graph shape is never proof. Dependency DAG validity is only structural.
4. C3 means every assembled leaf has a visible certificate:
   - branch exhaustion certificate,
   - verified solver obligation,
   - verified external oracle check ID,
   - later, verified Lean theorem/proof artifact.
5. Contradiction/refutation traces must not use the current "any REFUTED check
   poisons the report" path. They need explicit refutation semantics before
   acceptance.
6. Lean/Z3 are generation-time or certification-time tools, not training-time
   dependencies.
7. For each new oracle, add at least one positive generated sample test and one
   falsifying negative test.

## Certification Vocabulary

Current useful levels:

- C0: shape-valid trace only.
- C1: final answer independently checked.
- C2: local proof leaf independently checked.
- C3: proof assembly with every leaf certified and graph dependencies closed.
- C4: formal proof kernel validation, intended for Lean-backed traces.

For the next loop, C3 is the main target. C4 is designed but not required until
the Lean bridge is implemented.

## What "Verified" Should Mean By Domain

### Algebra and Inequality

Verifier target:

- exact expression identity,
- exact inequality gap,
- equality attainability,
- domain/legal-transform checks,
- branch coverage for case proofs,
- proof-assembly graph where every algebra leaf is checked.

Current status:

- Stage 22 has the best pattern.
- Stage 12-14 have partial exact leaves but many uncaptured early substages.
- Stage 24.1 and 24.2 remain quarantined because current exact Stage 22 leaves
  are stage-gated and not generalized into a reusable algebra proof-leaf oracle.

Needed oracle work:

- Generalize Stage 22 exact leaf checks out of stage gating:
  - `inequality_gap`,
  - `finite_table`,
  - `affine_value`,
  - `branch_coverage`,
  - exact polynomial identity,
  - exact substitution identity,
  - exact equality witness.
- Add a legal-transform oracle:
  - no multiplying inequality by unknown sign,
  - no dividing by expression without nonzero proof,
  - square root only under nonnegative domain,
  - reciprocal only with sign/domain ledger.

Stage changes:

- Stage 18 should introduce these as formal proof-state atoms.
- Stage 19 should use them in 2-leaf assemblies.
- Stage 24.1 and 24.2 should become C3 once those leaves are generalized.

### Functional Equations

Verifier target:

- finite-domain exhaustive tables,
- affine candidate checking on a finite witness set,
- substitution dependency legality,
- domain/codomain membership,
- uniqueness branch coverage where finite,
- explicit "this only proves finite toy slice" markers.

Current status:

- Stage 22 has some FE-adjacent exact leaves.
- Stage 24.3 is quarantined because a finite table can mechanically certify a
  leaf but does not certify FE proof semantics.

Needed oracle work:

- FE domain/codomain oracle:
  - parse `domain=...`, `codomain=...`, `f(x)=...`, substitution bindings.
  - verify each substitution is legal under declared domain.
- FE candidate oracle:
  - check a candidate function against a finite set or bounded domain.
  - require explicit boundary "finite witness only" unless domain exhaustive.
- FE dependency graph:
  - every substitution line must declare dependencies.
  - no use of surjectivity/injectivity before a leaf proves it.

Stage changes:

- Stage 18.1/18.3/18.15 should teach typed claim extraction for FE.
- Stage 19.12 should be rebuilt as candidate plus uniqueness leaf.
- Stage 24.3 should stay quarantined until FE-specific semantics exist.

### Geometry

Verifier target:

- exact coordinate distance,
- exact inversion formula,
- directed angle modulo 180,
- cyclic predicate,
- tangent/parallel predicate,
- homothety scale chain,
- barycentric/mass point ratio,
- complex-plane unit-circle angle/rotation,
- graph assembly from checked geometry leaves.

Current status:

- Stage 21 is broad but mostly uncertified.
- Stage 24.5 and 24.11 have narrow certified slices through coordinate
  distance and inversion.
- The geometry curriculum is currently breadth-rich but validator-light.

Needed oracle work:

- Geometry predicate validator:
  - coordinate point representation,
  - nondegenerate checks,
  - parallel/perpendicular by dot/cross product,
  - cyclic by equal power or determinant,
  - tangent by radius-perpendicular or power condition.
- Directed angle oracle:
  - normalize angles modulo 180,
  - verify sum/difference claims,
  - reject invalid orientation shortcuts.
- Auxiliary construction validator:
  - constructed point lies on declared line/circle,
  - perpendicular foot actually perpendicular and incident,
  - parallel through point actually parallel and incident.
- Geometry proof assembly:
  - leaf certificates cite `geometry_*` check IDs,
  - graph dependencies ensure theorem preconditions are proven before use.

Stage changes:

- Stage 21 should become the main geometry certification stage.
- Stage 24.5/24.11 should stay narrow until Stage 21 validators are stronger.
- Add a new Stage 27 for geometry predicate validation if Stage 21 is too
  crowded.

### Number Theory

Verifier target:

- CRT pair/graph compatibility,
- modular inverse and linear congruence,
- Euler/Fermat/Wilson with preconditions,
- multiplicative functions,
- p-adic valuations and LTE,
- quadratic residue contradiction,
- descent/Vieta/Pell with explicit well-founded measure,
- proof assembly with refutation semantics.

Current status:

- Stage 23 has good exact coverage in early theorem families.
- Descent/Vieta/Pell/two-squares/exponential Diophantine remain weak.
- Stage 24.4 is certified through exact CRT.
- Stage 24.10 contradiction is quarantined because the global certifier treats
  REFUTED checks as poison, which is correct for ordinary proof data but not
  enough for contradiction proofs.

Needed oracle work:

- Contradiction/refutation mode:
  - distinguish "solver refutes false branch as intended" from "trace claim is
    refuted."
  - add `expected_refutation:` or `contradiction_leaf:` syntax.
  - only accept if the target branch is declared as assumed-for-contradiction.
- Descent measure oracle:
  - parse measure `m(n)` or tuple measure,
  - prove next state has smaller nonnegative measure,
  - verify no infinite descent in naturals.
- Vieta jumping oracle:
  - verify second root is integral,
  - verify positivity,
  - verify smaller root unless at base case.
- Pell recurrence oracle:
  - verify recurrence preserves equation,
  - verify base solution,
  - verify next solution calculation.

Stage changes:

- Stage 23.7-23.12 should be the NT validator buildout.
- Stage 24.10 should wait for contradiction semantics.

### Combinatorics

Verifier target:

- exact counting formulas,
- inclusion-exclusion,
- recurrence transitions,
- graph existence constraints,
- Burnside fixed counts,
- Catalan/reflection formulas,
- generating-function coefficient extraction,
- construction/bijection checks where finite.

Current status:

- Stage 20 and 23 have partial exact count coverage.
- Stage 24.6 is now narrowly certified through regular graph edge count.
- Larger proof assembly and bijection semantics remain weak.

Needed oracle work:

- Formula oracle expansion:
  - derangements,
  - restricted permutations,
  - Burnside rotations/reflections,
  - Catalan/reflection,
  - small generating functions.
- Small brute-force oracle:
  - for small `n`, enumerate to verify formula.
  - useful as a poison detector for generated traces.
- Graph oracle:
  - degree bounds,
  - simple graph constraints,
  - coloring constraints for small graphs.

Stage changes:

- Stage 20 should be upgraded from answer checks to proof-leaf checks.
- Stage 19.15 and 24.6 should assemble exact combinatorics leaves.

## Proposed Stage Plan

### Stage 18: Formal Proof-State Atoms

Intent:

Teach the model to expose the state needed by certifiers and later Lean/Z3
bridges.

Substages:

18.1 Claim extraction:
- parse givens into typed claims.
- exact fields: vars, domains, hypotheses, target.
- validator: schema and domain membership.

18.2 Dependency graph:
- claim/lemma/dependency closure.
- validator: closed acyclic graph.

18.3 Givens-goal normalization:
- rewrite problem statement into normalized target.
- validator: schema plus exact simple equivalence where possible.

18.4 Algebra leaf verification:
- polynomial identity, inequality gap, equality witness.
- validator: generalized algebra leaf oracle.

18.5 Geometry leaf verification:
- coordinate distance, parallel/perpendicular, cyclic predicate.
- validator: geometry predicate oracle.

18.6 Contradiction skeleton:
- assumption, contradiction target, refuted branch.
- validator: contradiction/refutation semantics.

18.7 Case proof skeleton:
- branch partition, branch coverage, per-branch leaf.
- validator: branch exhaustiveness.

18.8 Proof assembly:
- two to three checked leaves plus graph.
- validator: proof graph C3.

18.9 Theorem precondition ledger:
- theorem use requires explicit precondition IDs.
- validator: theorem precondition oracle.

18.10 Branch coverage ledger:
- finite residue/case partitions.
- validator: branch exhaustiveness.

18.11 Domain ledger:
- sign, nonzero, positivity, integer/natural membership.
- validator: legal transform oracle.

18.12 Equality attainability:
- equality witness satisfies all constraints.
- validator: equality witness oracle.

18.13 Dependency repair:
- missing predicate inserted before theorem use.
- validator: dependency graph plus theorem preconditions.

18.14 Semantic leaf status:
- leaf is verified, refuted-intended, or unknown.
- validator: report-status semantics.

18.15 Lean-shaped atoms:
- no Lean syntax yet, but typed claims and theorem-like names.
- validator: schema only initially, then Lean parser later.

18.16 Checked dependency assembly:
- miniature C3 proof assembly.
- validator: C3 proof graph.

Acceptance target:

- At least 75% of Stage 18 generated samples accepted at C2 or C3 after this
  loop.
- Do not force 18.15 to C3 until Lean bridge exists.

### Stage 19: Short Certified Proof Assemblies

Intent:

Bridge from local proof leaves to multi-leaf proof traces.

Substages:

19.1 AIME algebra answer assembly:
- current answer-oriented family.
- leave C1/C2 unless easy exact leaves exist.

19.2 AIME number theory answer assembly:
- CRT/residue exact leaves.
- target C2/C3.

19.3 AIME geometry answer assembly:
- coordinate distance and exact metric leaves.
- target C2/C3.

19.4 AIME combinatorics answer assembly:
- exact counts.
- target C2/C3.

19.5 Mixed two-domain handoff:
- one checked leaf exports interface to second checked leaf.
- target C3.

19.6 Olympiad algebra proof:
- nonnegative square/equality witness.
- target C3 after generalized algebra leaf oracle.

19.7 Olympiad NT contradiction proof:
- wait for contradiction semantics.

19.8 Olympiad combinatorics invariant proof:
- parity/invariant leaf plus transition proof.
- target C2 initially.

19.9 Olympiad geometry proof:
- cyclic/tangent/angle leaf.
- wait for geometry predicate oracle.

19.10 Multi-lemma algebra assembly:
- two exact algebra leaves.
- target C3.

19.11 Inequality assembly:
- bound plus equality audit.
- target C3.

19.12 FE assembly:
- candidate plus uniqueness.
- target C2/C3 only after FE oracle.

19.13 Geometry assembly:
- predicate then theorem.
- target C3 after geometry predicate oracle.

19.14 Domain handoff assembly:
- recurrence to congruence.
- target C3 if both leaves exact.

19.15 Combinatorics assembly:
- count leaf plus construction/bijection leaf.
- target C3 for finite exact families.

19.16 NT assembly:
- residue plus theorem precondition.
- target C3.

19.17 Distractor repair:
- rejected theorem use plus repaired missing lemma.
- target C2 first-move now; C3 later with theorem-precondition oracle.

19.18 Long numeric trace:
- large arithmetic leaf chain.
- target C2 or C3 with exact arithmetic chunk checks.

Acceptance target:

- At least 60% C3 after algebra/NT/combinatorics upgrades.
- Geometry/FE/contradiction assemblies remain quarantined until their validators exist.

### Stage 21: Certified Geometry

Intent:

Turn broad geometry coverage into trusted geometry leaves.

Substages and validator targets:

21.1 Directed angles:
- modulo 180 arithmetic.
- validator: directed angle normalizer.

21.2 Prove cyclic:
- equal angles or power products.
- validator: cyclic predicate from coordinates/algebra.

21.3 Tangent/parallel:
- tangent boundary, parallel boundary.
- validator: dot/cross/incidence.

21.4 Auxiliary point:
- point on line/circle.
- validator: construction incidence.

21.5 Auxiliary parallel/perpendicular:
- constructed line through point with relation.
- validator: line relation.

21.6 Spiral similarity:
- scale and angle from pairs.
- validator: complex or coordinate similarity.

21.7 Miquel configurations:
- likely quarantine until cyclic predicate robust.

21.8 Simson/pedal:
- collinearity predicate.
- validator: determinant zero.

21.9 Euler/nine-point/orthocenter:
- ratio/radius formulas.
- validator: coordinate formulas for toy cases.

21.10 Incenter/excenter:
- angle formulas.
- validator: angle arithmetic initially.

21.11 Inversion:
- currently partly certified.
- expand exact inversion formulas.

21.12 Homothety scale chain:
- scale multiplication.
- validator: ratio arithmetic.

21.13 Barycentric/mass synthesis:
- cevian ratio/mass point.
- validator: fraction ratio checks.

21.14 Complex-plane geometry:
- unit-circle angle and rotation.
- validator: complex multiplication/rotation.

21.15 Geometry multi-lemma assembly:
- checked geometry leaves plus graph.
- target C3 after enough leaf validators exist.

Acceptance target:

- First loop target: certify 21.1, 21.2, 21.3, 21.4, 21.5, 21.8, 21.11,
  21.12 at C2 or C3.
- Later loop target: 21.6, 21.7, 21.9, 21.10, 21.13, 21.14, 21.15.

### Stage 23: Certified Number Theory Deepening

Intent:

Certify theorem-family and descent traces beyond basic CRT/congruences.

Substages:

23.1 Euler/Fermat/Wilson:
- precondition and residue computation.
- target C2.

23.2 Non-coprime linear congruences:
- already close.
- target C2/C3.

23.3 CRT compatibility graph:
- already close.
- target C2/C3.

23.4 Multiplicative functions:
- phi/tau/sigma exact factorization.
- target C2.

23.5 Quadratic residue contradictions:
- needs contradiction semantics.

23.6 LTE/p-adic proofs:
- exact valuation.
- target C2.

23.7 Infinite descent II:
- needs descent measure oracle.

23.8 Vieta jumping II:
- needs second-root and descent oracle.

23.9 Pell recurrences:
- needs recurrence-preserves-equation oracle.

23.10 Sum of two squares obstruction:
- needs theorem-specific obstruction oracle.

23.11 Exponential Diophantine assembly:
- needs bounded search plus parity/residue leaves.

23.12 NT multi-lemma assembly:
- C3 after underlying leaves exist.

Acceptance target:

- First loop: 23.1-23.6 at C2/C3.
- Second loop: 23.7-23.12 after descent/refutation/Pell validators.

### Stage 24: Certified Capstone Assemblies

Intent:

High-SNR proof assemblies only where every leaf is certified.

Current C3 accepted:

- 24.4 NT proof assembly.
- 24.5 geometry proof assembly.
- 24.6 combinatorics proof assembly.
- 24.7 two-domain assembly.
- 24.8 three-domain assembly.
- 24.9 case split heavy proof.
- 24.11 construction heavy proof.

Remaining quarantined:

24.1 Algebra proof assembly:
- unblock by generalized algebra leaf oracle.

24.2 Inequality proof assembly:
- unblock by legal-transform/equality oracle.

24.3 Functional equation proof assembly:
- unblock by FE domain/substitution/candidate oracle.

24.10 Contradiction heavy proof:
- unblock by contradiction/refutation semantics.

24.12 Theorem-distractor rejection proof:
- unblock by theorem precondition oracle.

24.13 Proof repair/missing lemma:
- unblock by dependency repair plus theorem precondition oracle.

24.14 Formalization-ready proof state:
- unblock by Lean/type-state bridge.

24.15 IMO-lite full trace:
- should remain final target; do not certify by stitching toy leaves unless the
  semantics match the intended proof.

Acceptance target:

- Do not target 100% Stage 24 acceptance in one loop.
- Target 24.1, 24.2, 24.10 only after the relevant validators exist.
- Leave 24.14 and 24.15 for Lean integration.

## New Stage Proposals

### Stage 25: Formal Proof-State Atoms

Reason:

Stage 18 can carry some formalization, but a dedicated stage makes the Lean/Z3
bridge explicit.

Substages:

25.1 typed variable declarations
25.2 hypothesis normalization
25.3 theorem precondition extraction
25.4 goal-state normalization
25.5 local lemma statement extraction
25.6 dependency graph to theorem skeleton
25.7 finite-domain proof state
25.8 contradiction proof state
25.9 equality witness proof state
25.10 Lean-name candidate ledger
25.11 autoformalization ambiguity rejection
25.12 formal proof-state assembly

Verifier:

- schema validator first.
- Lean parser/type-check later.

### Stage 26: Certified Contradiction and Refutation

Reason:

Contradiction proofs are currently unsafe because ordinary refuted checks poison
the whole report.

Substages:

26.1 contradiction assumption ledger
26.2 explicit false branch target
26.3 modular contradiction
26.4 inequality contradiction
26.5 geometry degeneracy contradiction
26.6 graph impossibility contradiction
26.7 CRT incompatibility contradiction
26.8 parity contradiction
26.9 descent contradiction
26.10 multi-branch contradiction assembly

Verifier:

- expected-refutation semantics.
- branch-local refutation does not poison global report if and only if it is
  declared as an assumption-to-contradiction leaf.

### Stage 27: Geometry Predicate Validator Curriculum

Reason:

Geometry is too broad and too validator-light.

Substages:

27.1 point/line/circle typed objects
27.2 incidence
27.3 parallel/perpendicular
27.4 distance and midpoint
27.5 angle modulo 180
27.6 cyclic predicate
27.7 tangent predicate
27.8 power of point
27.9 auxiliary construction
27.10 homothety
27.11 inversion
27.12 complex rotation
27.13 barycentric ratio
27.14 geometry proof-leaf assembly
27.15 geometry multi-lemma assembly

Verifier:

- Python exact coordinate/complex/fraction checks first.
- Lean/AlphaGeometry-style symbolic prover later.

### Stage 28: Descent and Infinite Processes

Reason:

Olympiad NT and algebra require well-founded process reasoning.

Substages:

28.1 natural-number descent measure
28.2 lexicographic descent measure
28.3 Vieta jumping one-step descent
28.4 infinite descent contradiction
28.5 Pell recurrence preservation
28.6 recurrence invariant
28.7 minimal counterexample setup
28.8 minimal counterexample contradiction
28.9 descent proof assembly

Verifier:

- exact measure decreases.
- domain remains natural/integer.
- base case checked.

### Stage 29: Lean/Z3 Bridge

Reason:

We need a formal-proof path without using Lean/Z3 at training time.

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

Verifier:

- generated offline artifacts.
- certifier consumes artifact hash/status.
- no runtime training dependency.

### Stage 30: IMO-Lite Certified Proofs

Reason:

Stage 24.15 should not be certified by toy leaves. It needs its own target.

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

Verifier:

- C3 minimum.
- C4 preferred for Lean-backed leaves.
- no acceptance if any leaf is prose-only.

## Implementation Work Packages

### Package A: Generalize Algebra Leaves

Files likely touched:

- `src/olympiad_data/certification/oracles/algebra.py`
- `src/olympiad_data/generators/algebra/olympiad_expansion.py`
- Stage 18/19/24 generators as needed.

Acceptance:

- Stage 24.1 and 24.2 no longer C0 for exact generated samples.
- Negative tests refute bad gaps, bad equality witnesses, illegal transforms.

### Package B: Proof-Assembly Refutation Semantics

Files likely touched:

- `src/olympiad_data/certification/certifier.py`
- `src/olympiad_data/certification/oracles/proof_graph.py`
- number theory contradiction tests.

Acceptance:

- ordinary refuted check still poisons report.
- declared contradiction leaf can accept an expected refutation.
- Stage 24.10 can certify only with explicit contradiction leaf syntax.

### Package C: Geometry Predicate Oracle

Files likely touched:

- `src/olympiad_data/certification/oracles/geometry.py`
- Stage 21 generators.
- Stage 24.5/24.11 tests.

Acceptance:

- Stage 21.1-21.5, 21.8, 21.11, 21.12 have exact C2 leaves.
- Stage 21.15 can reach C3 for small exact assemblies.

### Package D: FE Domain/Substitution Oracle

Files likely touched:

- `src/olympiad_data/certification/oracles/algebra.py` or new `functional_equations.py`.
- Stage 18/19/22/24 FE generators.

Acceptance:

- FE substitution trace with illegal domain is refuted.
- finite exhaustive FE trace is accepted.
- Stage 24.3 remains rejected until full semantics are present or becomes
  accepted only for explicitly finite/exhaustive variants.

### Package E: Number-Theory Deep Validators

Files likely touched:

- `src/olympiad_data/certification/oracles/number_theory.py`
- Stage 23 generators.

Acceptance:

- Stage 23.7 descent has measure-decrease proof.
- Stage 23.8 Vieta jumping has second-root/descent proof.
- Stage 23.9 Pell has recurrence-preservation proof.

### Package F: Lean/Z3 Artifact Plan

Files likely touched:

- new artifact schema under certification.
- optional offline generation script.
- tests with tiny checked fixtures.

Acceptance:

- C4 can be represented without calling Lean during training.
- artifact includes source statement, generated formal statement, checker
  status, checker version, hash.

## Research Tasks Before Implementation

Use subagents for these if needed:

1. Survey Lean/Mathlib proof artifact formats that are stable enough to store
   as offline certificates.
2. Survey AlphaGeometry/DDAR-style geometry predicate representations and which
   are practical to implement locally.
3. Survey SMT proof logging feasibility for Z3; decide whether we store proof
   logs or just solver-verified obligations plus deterministic recomputation.
4. Survey miniF2F/PutnamBench statement granularity to align Stage 29/30 with
   later formal proof datasets.

This research should not block the next Python-oracle loop unless a design
choice affects file formats.

## Suggested Next /goal Prompt

```text
/goal Thoroughly implement the next certification roadmap slice from
Ai-notes/07-03-2026/Olympiad-Certification-Roadmap/SPEC.md.

Use subagents for independent packages. Start with live histograms and do not
trust memory. Prioritize:
1. Generalized algebra/inequality leaves for Stages 18, 19, and 24.1-24.2.
2. Contradiction/refutation semantics for Stage 24.10 and Stage 23 residue
   contradiction families.
3. Geometry predicate oracle for Stage 21 and Stage 24 geometry assemblies.

Do not certify Stage 24.3, 24.12, 24.13, 24.14, or 24.15 unless the exact
validator exists first. No trace should pass from graph shape or prose labels.

For every oracle:
- add positive generated-sample tests,
- add falsifying negative tests,
- run stage histograms before/after,
- run targeted pytest,
- run full pytest before committing.

Commit and push only after tests pass. Report exact verification commands and
the remaining quarantined substages.
```

## Open Questions For the maintainer

Resolved on 2026-07-03:

1. Formal proof-state atoms should begin in Stage 18 because they need to come
   before later proof assembly. A later Stage 25 can deepen them, but Stage 18
   must carry the first typed-atom bridge.
2. Stage 24.15 should move toward Lean-backed verification now rather than being
   deferred. Do not certify it by stitching toy leaves unless the semantics are
   genuinely IMO-lite proof semantics.
3. Geometry predicate validation is priority one because it is the harder and
   more coverage-deficient validator family.
4. Stage 22 algebra leaves should be audited and generalized by a dedicated
   subagent. Generalization is allowed, but only with negative tests that prevent
   accidental overreach.
5. Introduce the Lean bridge/artifact path now with a subagent. The first build
   should be a real offline certificate/artifact interface, even if only tiny
   fixtures are checked initially.

## Recommended Priority Order

Updated priority order after the maintainer decisions:

1. Build geometry predicate oracle first.
2. In parallel, audit and generalize algebra/inequality exact leaves.
3. In parallel, build the Lean certificate/artifact bridge.
4. Start moving formal proof-state atoms into Stage 18.
5. Upgrade Stage 19 assemblies using checked leaves.
6. Add contradiction/refutation semantics.
7. Add FE domain/substitution oracle.
8. Add NT descent/Vieta/Pell validators.
9. Use the Lean bridge to begin honest Stage 24.15 / Stage 30 certification.

Rationale:

- Geometry is the hardest remaining validator family and has the largest
  breadth-to-certification gap.
- Algebra generalization is small enough to parallelize safely and unlocks
  immediate Stage 24.1/24.2 acceptance.
- Lean/Z3 artifact work is no longer a future-phase deferral; it should begin
  now as an offline certification interface.
- Contradiction semantics remain important, but they should not block the
  geometry and Lean bridge work.
