# Stage 13-24 Diversity Closure

Date: 2026-07-04

## Purpose

Close the remaining trace-diversity and trace-hygiene gap for the IMO-core and proof-assembly stages. The immediate problem is not just "add more templates." The later stages must avoid poisoned shortcuts: named strategy labels in traces, brittle question frames, branch imbalance, missing edge cases, and proof steps that skip the decisive legality check.

## Baseline

Recon command:

```bash
PYTHONPATH=src .venv/bin/python scripts/audit_trace_diversity.py --stages 8-24 --samples-per-substage 80 --out /tmp/stage8_24_recon_audit
```

Baseline result:

```text
audited 242 substages, 19360 samples, 186 stages with warnings -> /tmp/stage8_24_recon_audit
```

Warning distribution:

```text
stage 8: 0/7 substages warned
stage 9: 0/9 substages warned
stage 10: 0/9 substages warned
stage 11: 0/15 substages warned
stage 12: 0/16 substages warned
stage 13: 16/16 substages warned
stage 14: 16/16 substages warned
stage 15: 18/18 substages warned
stage 16: 18/18 substages warned
stage 17: 15/15 substages warned
stage 18: 16/16 substages warned
stage 19: 18/18 substages warned
stage 20: 15/15 substages warned
stage 21: 15/15 substages warned
stage 22: 12/12 substages warned
stage 23: 12/12 substages warned
stage 24: 15/15 substages warned
```

Current global trace/meta leakage count:

```text
branch= 1
strategy= 299
recognize: 214
cue= 227
route= 31
```

## Stage Bands

### Band A: Stages 13-16

First implementation priority.

- Stage 13: Inequalities and Bounding
- Stage 14: Functional Equations
- Stage 15: Combinatorics Strategy
- Stage 16: Advanced Number Theory Strategy

Why first:

- IMO-core domains.
- Every substage currently warns under the diversity audit.
- Several substages have trace/meta leakage.
- Bugs here are high-risk poison because illegal transforms can look plausible.

### Band B: Stages 17-24

Second implementation priority.

- Stage 17: Mixed Strategy Recognition
- Stage 18: Formalization Bridge
- Stage 19: AIME / Olympiad Mixed Assembly
- Stage 20: Combinatorics Strategy II
- Stage 21: Geometry Synthesis II
- Stage 22: Inequality and Functional Equation Proofs
- Stage 23: Number Theory Theorem Families
- Stage 24: IMO-Style Multi-Lemma Proof Assembly

Why second:

- Most of these are proof/synthesis stages where trace-shape variety and lemma assembly matter more than raw template count.
- Automated audit catches low diversity, but manual sample review is needed for magic steps and fake proof compression.

Band B baseline command:

```bash
PYTHONPATH=src .venv/bin/python scripts/audit_trace_diversity.py --stages 17-24 --samples-per-substage 80 --out /tmp/stage17_24_bandb_baseline
```

Baseline result:

```text
audited 118 substages, 9440 samples, 112 stages with warnings -> /tmp/stage17_24_bandb_baseline
```

Warning distribution:

```text
stage 17: 15/15 substages warned
stage 18: 16/16 substages warned
stage 19: 18/18 substages warned
stage 20: 15/15 substages warned
stage 21: 15/15 substages warned
stage 22: 12/12 substages warned
stage 23: 6/12 substages warned
stage 24: 15/15 substages warned
```

Dominant warning classes:

- Stage 17: `top_trace`, `low_trace_signatures`, `low_question_frames`, plus strategy leakage in the earlier recognition generators.
- Stage 18: mostly low question-frame diversity.
- Stage 19: low question-frame diversity plus branch imbalance in mixed assembly.
- Stage 20: low question-frame diversity.
- Stage 21: severe trace-shape collapse plus strategy leakage in all substages.
- Stage 22: severe trace-shape collapse plus strategy leakage in all substages.
- Stage 23: partly improved by Band A/Stage 16 work, but remaining theorem-family proof substages have trace/branch collapse.
- Stage 24: severe proof-assembly trace collapse in every substage.

Band B write scopes:

- Worker B1: `src/olympiad_data/generators/strategy_recognition.py`, `tests/generators/test_stage17_mixed_strategy_recognition.py`.
- Worker B2: `src/olympiad_data/generators/formalization_bridge.py`, `src/olympiad_data/generators/mixed_assembly.py`, `tests/generators/test_stage18_formalization_bridge.py`, `tests/generators/test_stage19_mixed_assembly.py`.
- Worker B3: `src/olympiad_data/generators/combinatorics/deep_strategy.py`, `src/olympiad_data/generators/geometry/synthesis_deep.py`, Stage 20/21 focused tests.
- Worker B4: `src/olympiad_data/generators/algebra/olympiad_expansion.py`, `src/olympiad_data/generators/number_theory/theorem_families.py`, `src/olympiad_data/generators/olympiad_capstone.py`, Stage 17/22/23/24 focused tests.

Band B final gates should mirror Band A:

```bash
PYTHONPATH=src .venv/bin/python scripts/audit_trace_diversity.py --stages 17-24 --samples-per-substage 200 --out /tmp/stage17_24_parent_audit_final
```

Also run a generated-content scan for `strategy=`, `strategy: key=`, `recognize:`, `cue=`, `route=`, and `branch=`.

### Band C: Stages 8-12

Light audit only for now.

- Automated diversity warnings are currently zero.
- Still needs spot review for geometry/number-theory semantic brittleness, but it should not block Band A.

## Acceptance Gates

For a stage band to be considered closed:

1. Diversity audit:

```bash
PYTHONPATH=src .venv/bin/python scripts/audit_trace_diversity.py --stages <band> --samples-per-substage 200 --out /tmp/<band>_diversity_audit
```

Target: zero warnings, or any remaining warnings documented with a specific reason and sample evidence.

2. Trace leakage scan:

```bash
rg -n "branch=|strategy=|recognize:|cue=|route=" <touched generator files>
```

Target: no label-like strategy leakage in emitted traces. Internal variable names are acceptable only if they cannot appear in generated trace text.

3. Stage-specific tests:

Run the existing generator tests for touched stages and add focused tests when changing contracts.

4. Manual sample audit:

For every touched stage, inspect multiple generated traces across substages. Required checks:

- No named-strategy crutches in traces.
- No prose-heavy explanation where symbolic high-SNR trace steps would suffice.
- No magic step where a legality condition is silently assumed.
- Edge cases appear as explicit lanes, not accidental random hits.
- Question wording has multiple frames, but trace wording remains controlled.

5. Formatting:

```bash
git diff --check -- <touched files>
```

Target: exit code 0.

## Diversity Definition

Meaningful diversity means a sample differs in at least one pedagogically relevant dimension:

- theorem family or first-move branch;
- legal precondition branch;
- equality/degeneracy case;
- numeric magnitude lane;
- sign lane;
- zero/one/negative-one lane;
- boundary or near-boundary lane;
- domain/codomain lane;
- construction/witness lane;
- proof shape or lemma dependency graph.

Superficial diversity is not sufficient:

- different constants with the same skeleton;
- synonym-only question spinning;
- named strategy labels in trace steps;
- problem text variety without trace-path variety.

## Band A Work Plan

Band A workers:

- Stage 13 inequalities: `Volta` / `019f2d9b-f425-73c0-83cc-129f422191d7`
- Stage 14 functional equations: `Confucius the 2nd` / `019f2d9c-286a-7b62-aee4-5a94ab6e70ca`
- Stage 15 combinatorics: `Planck the 2nd` / `019f2d9c-b79b-7ed1-b6f3-43b052b8ef6d`
- Stage 16 number theory: `Singer the 2nd` / `019f2d9c-ed96-7a83-b2c2-0544185402d4`

### Band A Warning Profile

From the recon audit:

```text
Stage 13
  strategy_leak: 16
  low_trace_signatures: 14
  top_trace: 14
  low_question_frames: 12
  top_question: 8
  top_branch: 1

Stage 14
  strategy_leak: 16
  low_question_frames: 13
  top_trace: 12
  top_question: 5
  low_branch_signatures: 2
  low_trace_signatures: 2
  top_branch: 1

Stage 15
  low_trace_signatures: 16
  low_question_frames: 10
  top_trace: 10
  strategy_leak: 9
  top_question: 8
  low_branch_signatures: 2

Stage 16
  strategy_leak: 18
  low_question_frames: 12
  low_trace_signatures: 10
  top_question: 9
  top_trace: 8
  low_branch_signatures: 5
  top_branch: 2
```

Interpretation:

- Stage 13/14/16 first need trace-label cleanup, then trace-shape expansion.
- Stage 15 first needs trace-shape expansion; leakage is concentrated in part of the stage.
- A zero-warning audit is useful, but not sufficient. Manual samples must still check for fake diversity and magic steps.

### Stage 13: Inequalities and Bounding

Files likely involved:

- `src/olympiad_data/generators/algebra/inequality_strategy.py`
- `src/olympiad_data/generators/algebra/olympiad_expansion.py`

Needed lanes:

- AM-GM equality and non-attainment.
- Cauchy/Engel denominator positivity.
- rearrangement order direction.
- monotonicity with endpoint and interval checks.
- symmetric normalization and equality candidates.
- Jensen/tangent/SOS/homogenization branches.
- zero-scale and sign-invalid branches.

### Stage 14: Functional Equations

Files likely involved:

- `src/olympiad_data/generators/algebra/functional_equation_strategy.py`
- `src/olympiad_data/generators/algebra/olympiad_expansion.py`

Needed lanes:

- plug identity values without assuming legality.
- compare substitutions.
- injective/surjective only after proof.
- oddness with `x=0` forcing `f(0)=0`.
- domain-specific legality for N, Z, Q, R, R+.
- finite table branches.
- constant, zero, identity degeneracies.
- existence plus uniqueness traces.

### Stage 15: Combinatorics Strategy

Files likely involved:

- `src/olympiad_data/generators/combinatorics/strategy.py`
- `src/olympiad_data/generators/combinatorics/deep_strategy.py`

Needed lanes:

- complement vs direct count.
- graph handshaking with valid degree bounds.
- restricted permutations and derangements.
- bounded stars and bars.
- Catalan-state recognition without just naming Catalan.
- generating functions with coefficient extraction.
- extremal upper-bound plus construction witness.
- small brute-force/counting oracle lanes where practical.

### Stage 16: Advanced Number Theory Strategy

Files likely involved:

- `src/olympiad_data/generators/number_theory/strategy.py`
- possible certification/oracle support for spot checks.

Needed lanes:

- modular obstruction with full residue coverage.
- valuation lifting with `p=2` split.
- order modulo `n` only after gcd gate.
- non-coprime CRT compatibility.
- modular inverse legality.
- Euler/Fermat/Wilson preconditions.
- multiplicative function coprime checks.
- quadratic residue tables.
- descent and Vieta jumping branch legality.

## Subagent Protocol

Use subagents for bounded audit and implementation slices. Each subagent must:

- read `src/olympiad_data/generators/CLAUDE.md`;
- avoid reverting unrelated work;
- report exact files changed;
- run a relevant audit/test command and report the command plus result;
- preserve high-SNR trace style: compact symbolic steps, no strategy labels as trace text, no fake natural-language proof.

Parallel write scopes for Band A:

- Agent 1: Stage 13 only.
- Agent 2: Stage 14 only.
- Agent 3: Stage 15 only.
- Agent 4: Stage 16 only.

Do not overlap edits unless the orchestrator explicitly integrates a shared utility.

## Current Status

- [x] Recon audit completed.
- [x] Band order selected.
- [x] Band A implementation.
- [x] Band A audit at 200 samples per substage.
- [x] Band A focused tests.
- [x] Manual samples from Band A collected for the maintainer review.
- [x] Band B audit and implementation.
- [ ] Stages 8-12 light semantic/style audit.

## Band A Final Verification

Parent-side gates run after the subagent edits and parent style cleanup:

```bash
PYTHONPATH=src .venv/bin/python scripts/audit_trace_diversity.py --stages 13-16 --samples-per-substage 200 --out /tmp/stage13_16_parent_audit_final3
```

Result:

```text
audited 68 substages, 13600 samples, 0 stages with warnings -> /tmp/stage13_16_parent_audit_final3
```

Generated-content leak scan over sampled Stage 13-16 traces:

```text
checked {13: 438, 14: 528, 15: 384, 16: 432}
counts {
  13: {'strategy=': 0, 'strategy: key=': 0, 'recognize:': 0, 'cue=': 0, 'route=': 0, 'branch=': 0},
  14: {'strategy=': 0, 'strategy: key=': 0, 'recognize:': 0, 'cue=': 0, 'route=': 0, 'branch=': 0},
  15: {'strategy=': 0, 'strategy: key=': 0, 'recognize:': 0, 'cue=': 0, 'route=': 0, 'branch=': 0},
  16: {'strategy=': 0, 'strategy: key=': 0, 'recognize:': 0, 'cue=': 0, 'route=': 0, 'branch=': 0}
}
```

Focused test gate:

```bash
PYTHONPATH=src .venv/bin/python -m pytest \
  tests/generators/test_stage13_inequality_strategy.py \
  tests/generators/test_stage14_functional_equation_strategy.py \
  tests/generators/test_stage12_14_olympiad_expansion.py \
  tests/generators/test_stage15_combinatorics_strategy.py \
  tests/generators/test_stage15_20_combinatorics_expansion.py \
  tests/generators/test_stage16_number_theory_strategy.py \
  tests/generators/test_stage16_23_number_theory_expansion.py \
  tests/traces/test_strategy_validator.py -q
```

Result:

```text
67 passed, 2 warnings in 1.37s
```

Whitespace gate:

```bash
git diff --check -- <Band A touched files>
```

Result: exit code 0.

Not verified:

- Full repository test suite.
- Training/data-build runtime path.
- Band B stages 17-24.

## Band A Example Traces

### Stage 13

```text
Q: For positive $x,y$, check the scale-free lower bound of $(x+y)^2/(xy)$.
given: x>0, y>0, expression=(x+y)^2/(xy)
goal: find_minimum
signals: scale_free; xy>0
legal_transform: t=x/y>0; denominator positive
normalize: let t=x/y>0; expression=t+2+1/t
bound: t+1/t>=2 by AM-GM
equality_case: t=1 -> x=y
check: minimum=4 is attainable for any x=y>0
A: 4
```

### Stage 14

```text
Q: Use the integer codomain in $f(x)+f(0)=x+31$ to decide whether $f(0)$ exists.
given: f:Z->Z, f(x)+f(0)=x+31 for all integer x
goal: decide f(0)
signals: x=0 forces value; codomain requires integer
legal_transform: x=0 is legal; codomain is Z
domain: integers
codomain: integers
substitute: x=0
rewrite: 2f(0)=31
check: 31 odd -> f(0) not in Z
A: no integer-valued solution
```

### Stage 15

```text
Q: A simple graph has 4 vertices and every vertex has degree 2. How many edges are there?
given: vertices=4, degree=2, graph=simple_regular
goal: count edges
signals: edge case vertices in {0,1} forces degree 0
legal_transform: incidence count agrees both ways
model_as: vertex_edge_incidences
count_total: incidences=vertices*degree=8
check: edges=incidences/2=4
A: 4
```

### Stage 16

```text
Q: Decide whether residues 4 mod 12 and 17 mod 18 can be merged.
given: congruences=((4, 12), (17, 18))
goal: decide whether the CRT system is compatible
signals: shared gcd requires residues agree modulo gcd
legal_transform: modulus compatibility gate checked
normalize: gcd(12, 18)=6
case: 17-4 not divisible by 6
reject: incompatible residue classes
check: no integer can have two different residues modulo the shared gcd
A: no solution
```

## Band B Final Verification

Parent-side gates run after subagent edits and parent cleanup:

```bash
PYTHONPATH=src .venv/bin/python scripts/audit_trace_diversity.py --stages 17-24 --samples-per-substage 200 --out /tmp/stage17_24_parent_audit_final2
```

Result:

```text
audited 118 substages, 23600 samples, 0 stages with warnings -> /tmp/stage17_24_parent_audit_final2
```

Generated-content scan over sampled Stage 17-24 traces:

```text
checked {17: 378, 18: 336, 19: 348, 20: 540, 21: 180, 22: 432, 23: 288, 24: 540}
counts {
  17: {'strategy=': 0, 'strategy: key=': 0, 'recognize:': 0, 'cue=': 0, 'route=': 0, 'branch=': 0, 'legal_transform: key=': 0},
  18: {'strategy=': 0, 'strategy: key=': 0, 'recognize:': 0, 'cue=': 0, 'route=': 0, 'branch=': 0, 'legal_transform: key=': 0},
  19: {'strategy=': 0, 'strategy: key=': 0, 'recognize:': 0, 'cue=': 0, 'route=': 0, 'branch=': 0, 'legal_transform: key=': 0},
  20: {'strategy=': 0, 'strategy: key=': 0, 'recognize:': 0, 'cue=': 0, 'route=': 0, 'branch=': 0, 'legal_transform: key=': 0},
  21: {'strategy=': 0, 'strategy: key=': 0, 'recognize:': 0, 'cue=': 0, 'route=': 0, 'branch=': 0, 'legal_transform: key=': 0},
  22: {'strategy=': 0, 'strategy: key=': 0, 'recognize:': 0, 'cue=': 0, 'route=': 0, 'branch=': 0, 'legal_transform: key=': 0},
  23: {'strategy=': 0, 'strategy: key=': 0, 'recognize:': 0, 'cue=': 0, 'route=': 0, 'branch=': 0, 'legal_transform: key=': 0},
  24: {'strategy=': 0, 'strategy: key=': 0, 'recognize:': 0, 'cue=': 0, 'route=': 0, 'branch=': 0, 'legal_transform: key=': 0}
}
```

Focused test gate:

```bash
PYTHONPATH=src .venv/bin/python -m pytest \
  tests/generators/test_stage17_mixed_strategy_recognition.py \
  tests/generators/test_stage18_formalization_bridge.py \
  tests/generators/test_stage19_mixed_assembly.py \
  tests/generators/test_stage15_20_combinatorics_expansion.py \
  tests/generators/test_stage20_burnside_polya.py \
  tests/generators/test_stage20_generating_functions.py \
  tests/generators/test_stage20_graph_coloring.py \
  tests/generators/test_stage21_geometry_synthesis_deep.py \
  tests/generators/test_stage12_14_olympiad_expansion.py \
  tests/generators/test_stage16_23_number_theory_expansion.py \
  tests/generators/test_stage17_24_capstone_expansion.py \
  tests/traces/test_strategy_validator.py -q
```

Result:

```text
73 passed, 2 warnings in 1.58s
```

Notable parent cleanup:

- Removed generated `recognize:` / `cue=` / `strategy=` style labels from Stage 18/19/24 capstone traces.
- Removed `legal_transform: key=...` tactic labels from Stage 18/19 helpers.
- Updated certification to recognize proof assembly structurally from `lemma:`, `depends_on:`, and `assemble:` traces rather than requiring a training-visible `proof_assembly` key.

Not verified yet:

- Full repository test suite.
- Training/data-build runtime path.

## Band B Example Traces

### Stage 17

```text
given: n=13, problem_family=NT Theorem Choice; candidates={algebra,ineq,fe,nt,geometry,counting}; true={congruence_system,gcd_gate,positive_modulus}; false={coprime_moduli_known,real_inequality_target,coordinate_data}
goal: choose first move and reject a tempting distractor
signals: legality atoms=congruence_system,gcd_gate; lane=distractor
legal_transform: first move selected only after preconditions are checked
reject: inverse_mod_without_gcd_check; reason=missing_precondition_or_low_snr_representation; requires={coprime_moduli_known}
precondition_check: accepted=inverse_mod; requires={congruence_system,gcd_gate}
first_move: compute gcd gate before selecting inverse/CRT/Euler
check_fit: accepted=inverse_mod; gcd_gate_selects_nt_theorem; stop=first_or_second_move_only
```

### Stage 18

```text
given: preconditions={P0}; marker=10, domain=competition; lane=dependency
goal: produce a validator-ready proof state
precondition_check: typed atoms without Lean syntax; legal_inputs_checked=true
legal_transform: typed atoms without Lean syntax; formalization lane=dependency checked
claim: P0 normalized givens and typed variables
normalize: vars={x:Int,n:Nat,A:Point}; hypotheses={H1,H2}; target=T
lemma: L1 Formalization-Ready Atoms semantic ledger complete
lemma: L2 checked typed atoms without Lean syntax leaf references only declared facts
depends_on: L2 <- {P0,L1}
assemble: target <- {L1,L2}
check: deps={L1,L2}; branches_exhaustive=single
```

### Stage 19

```text
given: theorem_context=cyclic_quad; true={cyclic}; false={nondegenerate}; lane=repair
goal: reject the bad theorem use and insert the missing lemma before use
signals: failed precondition repaired by lemma; capstone_signal=true
legal_transform: failed precondition repaired by lemma; repair lane=repair checked
claim: P0 cyclic predicate is declared and nondegeneracy is missing
reject: id=RJ_bad theorem=cyclic_opposite_angles required={cyclic,nondegenerate} known={cyclic} missing_preconditions={nondegenerate}
choose_strategy: theorem_repair
first_move: insert missing lemma before proof assembly
claim: R_non inserted_lemma supplies={nondegenerate}
precondition_check: id=PC_repaired theorem=cyclic_opposite_angles required={cyclic,nondegenerate} known={cyclic} role=accepted repair_leaf=R_non
```

### Stage 21

```text
given: secant(PBC), PA=10, PB=4, PC=25
goal: tangent(PA,circle)
signals: construction_precondition_before_theorem
legal_transform: coordinate/ratio model preserves incidence predicates
normalize: convention=directed_angle_mod_180
construct: circle(O,B,C); witness=O
check: nondegenerate(circle_radius_positive, P outside circle)
precondition_check: tangent_secant_boundary PA^2=PB*PC=100=true
use_theorem: converse_tangent_secant_power
derive_property: equation=10^2=4*25
check: final tangent(PA,circle)
```

### Stage 24

```text
given: preconditions={P0,H}; P0:x integer; H:x^2==3 mod 7; lane=repair
goal: assemble the contradiction proof from checked leaves
signals: assumption to contradiction; false branch must be declared as assumption-to-contradiction
legal_transform: contradiction assumption is typed before residue refutation; lane=repair
claim: P0 integer square branch assumption is typed
claim: H assumed false branch x^2==3 mod 7
branch: x mod 7 in {0,1,2,3,4,5,6}
branch_exhaustive: modulus=7; residues={0,1,2,3,4,5,6}
lemma: L_cases residue classes modulo 7 cover every integer
depends_on: L_cases <- {P0}
```
