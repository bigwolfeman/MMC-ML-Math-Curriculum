# Trace Diversity Closure Plan

Date: 2026-07-03

## Problem Statement

The current curriculum has broad topic coverage, certification coverage, and now
run-config bundles. That is not enough for training. A substage can still be
mathematically correct but have only a few hundred meaningful samples before the
model is seeing the same prompt/trace skeleton again.

The graduation regime makes this severe:

- 600 training steps per eval window.
- 6 consecutive perfect evals for many run configs.
- batch size commonly 32.
- One graduation can expose the model to roughly `600 * 6 * 32 = 115,200`
  training samples before it leaves a pool.

If a substage has only 150-300 meaningful samples, OOD evals become suspect and
the model can spend most of the stage memorizing presentation instead of
forming the intended generalized solution. The fix is not just more question
spinning. We need bundle-level sampling plus explicit semantic diversity inside
each member generator.

## Current Ground Truth

Live registry check on 2026-07-03:

```text
Stages 5-40: every configured substage has at least one registered generator.
```

So the next task is not missing generator coverage. It is distribution quality.

Recent supporting work:

- `Ai-notes/07-03-2026/Trace-Variety-Audit/PLAN.md` defines the first-pass
  variety concept and documents prompt-surface repairs.
- `configs/runs/stage20_full.yaml` introduces pseudo-substage bundles for Stage
  20 so several thin substages can train/evaluate as one larger pool.
- Bundle support is implemented in run config schema, sampler expansion,
  run-config graduation, and bundle eval member sampling.

## Definition: Meaningful Diversity

Meaningful diversity is not raw sample count. It is the number of samples that
remain meaningfully distinct after removing accidental variation.

We need four independent axes.

### 1. Question Surface Diversity

Question text can vary because it is outside the scratchpad. The goal is robust
input parsing without teaching a fixed phrase.

Metrics:

- normalized question frame count, with numbers/symbol names replaced.
- repeated prefix/suffix dominance.
- notation family coverage: ASCII, UTF-8, LaTeX where relevant.
- variable/order permutations where mathematically meaningful.

Minimum gates:

- atomic computational substages: at least 8 normalized frames per bundled pool.
- strategy/proof substages: at least 12 normalized frames per bundled pool.
- no exact suffix above 35% in a 200-sample audit.
- no strategy name leakage in the question unless the stage is explicitly a
  strategy-recognition stage.

### 2. Trace Signature Diversity

Trace prose must not be spun casually. Scratchpads should remain canonical,
symbol-dense, and high SNR. Variety should come from different mathematical
branches, not word noise.

Metrics:

- structure-normalized trace signature: replace concrete numbers/variables with
  placeholders but preserve operation sequence.
- operation sequence signature: list of `ReasoningStep.operation`.
- step-count histogram.
- lemma dependency graph signature for proof stages.

Minimum gates:

- atomic drill substage: at least 4 trace signatures per bundled pool.
- algebra/NT/geometry strategy pool: at least 8 trace signatures.
- proof assembly pool: at least 12 trace signatures and at least 4 dependency
  graph shapes.
- no single trace signature above 40% unless the substage is intentionally
  canonical and bundled with other signatures.

### 3. Semantic Branch Diversity

This is the core gap. A generator must expose several mathematically distinct
branches of the concept.

Examples:

- Algebra: repeated root vs two roots vs no real roots; denominator forbidden vs
  legal; leading coefficient 1 vs non-1; sign flip vs no sign flip.
- Inequalities: equality case attained vs not attained; multiply by negative
  vs positive; denominator sign split; AM-GM normalization vs square completion.
- Number theory: coprime CRT vs non-coprime compatible vs incompatible; unit
  residue vs zero residue; valuation boundary cases.
- Geometry: precondition holds vs fails; cyclic vs non-cyclic; tangent vs
  secant; auxiliary construction choice A/B/C.
- Combinatorics: empty/full sets; impossible simple graph; deficient Hall set;
  Burnside fixed-count branches; bijection forward/inverse branch.
- Abstract algebra: identity/inverse edge cases; subgroup closure failure;
  coset size boundary; ideal/unit/zero-divisor branches.

Minimum gates:

- every nontrivial generator exposes a `branch_signature` conceptually, either
  explicitly in metadata or recoverably from trace operations/problem type.
- at least 6 branch signatures per bundled pool for school-algebra pools.
- at least 10 branch signatures per olympiad strategy/proof pool.
- at least 20% combined probability mass on edge/degenerate/precondition
  branches where mathematically meaningful.

### 4. Parameter and Magnitude Diversity

The model is strong at small arithmetic, but long traces are especially valuable
for larger numbers. The generator must deliberately hit boundary strata.

Required strata where meaningful:

- `0`, `1`, `-1`.
- near powers of ten: `9/10`, `99/100`, `999/1000`, `9999/10000`.
- sign changes and cancellation to zero.
- magnitude mix: small, medium, large, and very large if the trace supports it.
- scientific notation and significant-figure branches in relevant later algebra
  and applied math stages.
- graph/combinatorics boundaries: empty graph, complete graph, impossible
  degree, `n=0/1/2`, `k=0/1/n/n+1`.

Minimum gates:

- in a 500-sample audit, every required edge stratum for that generator appears
  at least once.
- edge strata combined weight generally 15-30%, with explicit exceptions for
  stages where edge cases collapse the concept.
- large-number branch appears at least 10% in stages whose traces are designed
  to teach long computation.

## The New Audit Tool

Build a deterministic audit tool before broad repairs:

```bash
PYTHONPATH=src python scripts/audit_trace_diversity.py \
  --stages 6,7,8,9,10,11,12,13,14,15,16,17,18,19,20,21,22,23,24,29,30,31,32,33,34,35,36,37,38,39,40 \
  --samples-per-substage 200 \
  --out Ai-notes/07-03-2026/Trace-Diversity-Closure/audits
```

The tool should emit:

- JSONL raw sample summaries.
- Markdown per-stage reports.
- a global sorted warning table.
- optional before/after diff mode.

Sample record schema:

```json
{
  "stage": "20.5",
  "generator": "matchings_hall_lite_20_5",
  "seed": 17,
  "problem_type": "edge",
  "question": "...",
  "question_frame": "... # ...",
  "answer": "0",
  "trace_ops": ["given", "goal", "precondition_check", "check", "answer"],
  "trace_signature": "given:#|goal|check:Hall fails|answer:#",
  "branch_signature": "hall:deficient_subset",
  "edge_tags": ["k_gt_n", "impossible"],
  "magnitude_tags": ["small_n", "boundary_k"],
  "certification": "pass"
}
```

Do not require all generators to expose metadata in the first pass. The audit
can infer weak signatures from question/trace text. But the repair pass should
gradually add explicit metadata helpers where the inference is too weak.

## Effective Sample Capacity Estimate

We need a boring, conservative metric, not a fake precision number.

For each stage pool:

1. Generate 1,000 samples with fixed seeds.
2. Normalize into `(question_frame, trace_signature, branch_signature,
   edge_tags, magnitude_tags)`.
3. Count unique composite signatures.
4. Compute top-signature dominance and entropy.
5. Estimate whether a 115k-sample graduation will be overexposed.

Initial warning bands:

- **Critical:** fewer than 1,000 composite signatures per bundled pool, or top
  signature > 10%.
- **Weak:** 1,000-3,000 composite signatures, or top signature > 5%.
- **Acceptable initial target:** 3,000-10,000 composite signatures and no top
  signature > 3%.
- **Strong:** above 10,000 composite signatures with good edge coverage.

This metric intentionally undercounts numeric-only variation. It measures
semantic/trace diversity, not raw combinatorial parameter count.

## Bundle Strategy

Bundles are a sampling tool, not a substitute for generator diversity.

Use bundles when:

- several adjacent substages are the same SGS family.
- a single substage is too thin but its neighbors complete the concept.
- graduation should require competence across the combined pool.

Do not bundle when:

- the substages are ordered prerequisites.
- one member is substantially harder and will dominate failure.
- eval should isolate a single new skill.

Immediate bundle configs to create after Stage 20:

- `configs/runs/stage6_bundled.yaml`
  - polynomial operations/factoring
  - equations/systems/rational/radical
  - functions/sequences/modeling
  - inequalities/sign charts/parameters
  - scientific notation/large-number algebra
- `configs/runs/stage7_8_strategy_bundled.yaml`
  - algebraic strategy bridge
  - number theory strategy bridge
- `configs/runs/stage9_11_geometry_bundled.yaml`
  - angle/similarity foundations
  - circle power/cyclic/tangent
  - synthesis/coordinate/auxiliary construction
- `configs/runs/stage12_16_competition_bundled.yaml`
  - algebra/inequalities/NT/combinatorics competition families
- `configs/runs/stage17_24_proof_bundled.yaml`
  - first-move recognition
  - formal atoms
  - mixed proof assembly
  - geometry/combinatorics/NT proof strategy
- `configs/runs/stage29_40_post_imo_bundled.yaml`
  - IMO-lite capstone
  - statistics/probability/linear algebra/boolean/abstract algebra/etc.

Each bundle must define both `sample_stages` and `eval_stages`. Eval stages can
be a stricter subset only when the omitted stages are pure warmup variants.

## Repair Pass Order

### Phase 0: Baseline Tooling

Implement `scripts/audit_trace_diversity.py` and tests for normalization.

Acceptance gates:

- Can sample any registered substage deterministically.
- Can include explicit problem types.
- Emits JSONL and Markdown.
- Fails gracefully with generator name/stage if generation errors.
- Does not require certification to be enabled, but records oracle status when
  available.

### Phase 1: Bundle Expansion

Create bundle configs for the stage bands above.

Acceptance gates:

- YAML schema tests load every bundle.
- sampler tests confirm no bundle ID reaches shard lookup.
- each bundle report includes member counts and eval member list.

### Phase 2: Critical Diversity Repairs

Run audit over stages 6-40 and sort by critical warnings. Repair worst bands
first.

Likely first targets:

1. Stage 20 combinatorics strategy/proofs.
   - Remove trace strategy-name leakage.
   - Add branch variants per family.
   - Expand proof assembly dependency graphs.
2. Stage 17 first-move recognition.
   - Make distractors real and varied.
   - Ensure the trace explains discrimination without naming the answer pattern
     too cheaply.
3. Stage 19/21/24 proof assembly.
   - Require 2-4 lemma shapes.
   - Vary dependency graphs and rejection/precondition branches.
4. Stage 6 algebra.
   - Add explicit degenerate/boundary families for equations, signs, roots,
     rational denominators, literal equations, large coefficients.
5. Stage 9-11 geometry.
   - Add precondition and auxiliary-construction branches.
   - Increase trace length only where it reduces magic.

### Phase 3: Edge-Case Weighting

Introduce local edge samplers where generators currently rely on uniform
randomness.

Implementation pattern:

```python
branch = rng.choices(
    ["core", "zero", "one", "boundary", "large", "reject"],
    weights=[55, 8, 7, 15, 10, 5],
)[0]
```

Prefer a shared helper only after the second or third repeated implementation
shape is visible. Do not prematurely force unrelated domains into one edge API.

Acceptance gates:

- 500-sample audit shows edge strata are hit.
- generator tests assert at least one representative for critical branches.
- certified stages still pass their oracle tests.

### Phase 4: Trace Skeleton Repairs

For each critical stage, add real mathematical branch variants.

Allowed:

- different case split structures.
- different lemma counts.
- different theorem precondition checks.
- different constructive witness vs impossibility traces.
- different algebraic normal forms.

Forbidden:

- spinning scratchpad prose.
- strategy-name labels as shortcuts in traces.
- magic steps that compress the current stage's new concept.
- lowering certification strictness to admit more variants.

### Phase 5: Capacity Gate

After repairs, rerun audit at 1,000 samples per substage and 5,000 per bundle.

Minimum closeout:

- no critical bundle warnings.
- every bundled pool at least acceptable by composite signature count.
- all required edge strata present.
- no top trace signature above 40% inside a substage or 10% inside a bundle.
- full focused generator/certification tests pass.

## Subagent Plan

Use one subagent for tooling and several domain subagents for repair. Main agent
audits and merges.

### Tooling Agent

Scope:

- `scripts/audit_trace_diversity.py`
- tests for normalization/signature extraction
- no generator repairs

Deliverables:

- audit CLI.
- JSONL/Markdown output.
- documented thresholds.

### Bundle Agent

Scope:

- run-config bundle YAMLs only.
- schema tests for new bundle configs.

Deliverables:

- all stage-band bundle configs load.
- bundle reports list member/eval stage maps.

### Algebra/NT Agent

Scope:

- stages 6, 7, 8, 12, 13, 14, 16, 22, 23.

Priorities:

- degeneracy/root taxonomy.
- sign-aware transformations.
- non-coprime CRT and valuation branches.
- hidden-structure distractors.
- large-number traces and scientific notation.

### Geometry/Proof Agent

Scope:

- stages 9, 10, 11, 17, 18, 19, 21, 24, 29, 30.

Priorities:

- geometry theorem preconditions.
- auxiliary construction branches.
- proof atom/lemma graph diversity.
- first-move distractors.

### Combinatorics/Discrete Agent

Scope:

- stages 15, 20, 31, 33, 36, 37, 38, 39, 40 when discrete/formal.

Priorities:

- graph feasibility/impossibility edges.
- Burnside fixed-point branch variation.
- Hall deficient subsets.
- bijection forward/inverse/rejection traces.
- abstract algebra identities/substructures/quotients/rings edge cases.

### Post-IMO Applied Agent

Scope:

- stages 31-40 not owned above.

Priorities:

- statistics/probability distribution families.
- linear algebra singular/rank/nullspace/eigen edge cases.
- boolean algebra normal forms and equivalence branches.
- calculus/ML bridge boundary cases.

## Verification Commands

For a full diversity repair loop:

```bash
PYTHONPATH=src .venv/bin/python scripts/audit_trace_diversity.py \
  --samples-per-substage 200 \
  --out Ai-notes/07-03-2026/Trace-Diversity-Closure/audits/before

PYTHONPATH=src .venv/bin/python -m pytest -q tests/generators tests/certification

PYTHONPATH=src .venv/bin/python scripts/audit_trace_diversity.py \
  --samples-per-substage 1000 \
  --out Ai-notes/07-03-2026/Trace-Diversity-Closure/audits/after

PYTHONPATH=src .venv/bin/python -m pytest -q
```

Report exact pass/fail counts. Do not claim a stage is diversity-fixed unless
the before/after audit shows warning reduction.

## Open Design Decisions

1. Whether bundle graduation thresholds should stay at 6 perfect evals for every
   bundle or be adjusted upward for very broad pools.
2. Whether to make `branch_signature` a first-class `Problem` metadata field or
   infer it from `problem_type`/trace text for now.
3. Whether to require every generator to expose an `edge_tags` helper during
   repair, or only critical stages.
4. Whether eval samples should be stratified by branch inside a bundle instead
   of uniformly sampled from member substages.

Recommendation:

- Implement audit inference first.
- Add explicit metadata only where inference fails.
- Keep training sample distribution stochastic.
- Make eval distribution stratified sooner, because it directly protects
  graduation from being passed by narrow competence.
