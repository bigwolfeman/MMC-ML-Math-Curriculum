# /goal Spec: Trace Diversity Closure

Date: 2026-07-03

## Objective

Close the highest-impact trace diversity deficits found by the 200-sample audit,
without weakening correctness or corrupting the high-SNR trace style.

This is not a “fix every warning” loop. The target is systemic repair:

- add bundle-aware audit and run configs;
- repair the worst IMO-core trace collapses;
- prove improvement with before/after audit deltas;
- keep all tests/certification gates green.

Primary evidence:

- `Ai-notes/07-03-2026/Trace-Diversity-Closure/PLAN.md`
- `Ai-notes/07-03-2026/Trace-Diversity-Closure/AUDIT.md`
- `Ai-notes/07-03-2026/Trace-Diversity-Closure/audits/broad_200/metrics.json`
- `Ai-notes/07-03-2026/Trace-Diversity-Closure/audits/broad_200/SUMMARY.md`

Audit baseline:

```text
488 substages audited
97,600 samples generated
448 stages with warnings
0 generator errors
Dominant failure: repeated normalized trace skeletons
```

## Non-Negotiables

1. Do not spin scratchpad/proof trace prose just to create apparent diversity.
   Trace variety must come from mathematical branches, lemma graphs,
   precondition checks, case splits, witnesses, and different operation
   sequences.
2. Do not weaken certification/oracle checks.
3. Do not add fake metadata or placeholders that make the audit look better
   while generation stays semantically identical.
4. Do not hide generator failures. The audit must report errors with stage and
   generator name.
5. Do not call a band fixed unless before/after audit numbers show material
   improvement.
6. If a stage is intentionally canonical, bundle it with adjacent complementary
   substages instead of pretending the single substage has large capacity.

## Current Code State Assumptions

These are expected to already exist before the /goal run starts:

- `scripts/audit_trace_diversity.py`
- `tests/scripts/test_audit_trace_diversity.py`
- bundle support in run config schema, sampler, and train loop
- `configs/runs/stage20_full.yaml`

Before editing, verify:

```bash
PYTHONPATH=src .venv/bin/python -m pytest -q tests/scripts/test_audit_trace_diversity.py
PYTHONPATH=src .venv/bin/python scripts/audit_trace_diversity.py \
  --stages 20 \
  --samples-per-substage 20 \
  --out Ai-notes/07-03-2026/Trace-Diversity-Closure/audits/pre_goal_smoke
```

## Pass Structure

The whole job is large. Prefer doing Pass 1 and Pass 2 in the next autonomous
loop. Continue into later passes only if the first two are stable and tests are
green.

## Pass 1: Infrastructure and Bundle Surface

### Goals

Make audit output actionable at bundle level and create the missing bundled run
configs so training can avoid tiny isolated substages.

### Tasks

1. Extend `scripts/audit_trace_diversity.py`:
   - add `--bundle-config configs/runs/<file>.yaml`;
   - compute bundle-level metrics by aggregating `sample_stages`;
   - compute eval-stage metrics separately if `eval_stages` differs;
   - emit `bundle_metrics.json` and a `BUNDLES.md` report.

2. Add strategy-leak detection:
   - flag trace strings containing `strategy=`;
   - flag overly direct `recognize: strategy`;
   - flag question text with exact strategy names from generator specs where
     possible;
   - do not fail the audit, just report `strategy_leak` warnings.

3. Add tests for:
   - bundle config loading in the audit tool;
   - bundle aggregation from synthetic sample rows;
   - strategy-leak warning detection.

4. Create bundled run configs:
   - `configs/runs/stage6_bundled.yaml`
   - `configs/runs/stage7_8_strategy_bundled.yaml`
   - `configs/runs/stage9_11_geometry_bundled.yaml`
   - `configs/runs/stage12_16_competition_bundled.yaml`
   - `configs/runs/stage17_24_proof_bundled.yaml`
   - `configs/runs/stage29_40_post_imo_bundled.yaml`

5. Add schema tests that load every new bundle config.

### Bundle Grouping Guidance

Do not bundle purely by parent stage when the skill transition is too steep.
Bundle by SGS family.

Examples:

- Stage 9-11 geometry:
  - foundations: `9.1`-`9.9`
  - circle: `10.1`-`10.9`
  - synthesis: `11.1`-`11.15`
- Stage 17-24 proof:
  - first-move recognition: `17.*`
  - formal atoms: `18.*`
  - mixed assembly: `19.*`
  - combinatorics/geometry/NT strategy proof: `20.*`, `21.*`, `22.*`, `23.*`
  - formal bridge: `24.*`
- Stage 29-40 post-IMO:
  - formal bridge/IMO-lite: `29.*`, `30.*`
  - probability/stats/discrete/boolean/linear algebra/calculus/ML/abstract
    algebra grouped by domain, not one huge undifferentiated pool.

### Acceptance Gates

Run:

```bash
PYTHONPATH=src .venv/bin/python -m pytest -q \
  tests/scripts/test_audit_trace_diversity.py \
  tests/runs/test_schema.py \
  tests/runs/test_bundle_completion.py \
  tests/datasets/test_bundle_curriculum_sampler.py

PYTHONPATH=src .venv/bin/python scripts/audit_trace_diversity.py \
  --bundle-config configs/runs/stage9_11_geometry_bundled.yaml \
  --samples-per-substage 50 \
  --out Ai-notes/07-03-2026/Trace-Diversity-Closure/audits/pass1_geometry_bundle
```

Required:

- no generator errors;
- bundle reports generated;
- all bundle YAMLs load;
- no bundle ID reaches shard lookup in existing sampler tests.

## Pass 2: Central IMO Repair

Target bands:

- stages `9-11`
- stages `18-20`

Reason: these are central IMO skills and currently have severe trace collapse.

### Subagent Split

Use subagents, but keep merge/audit ownership in the main agent.

#### Geometry Agent

Scope:

- `src/olympiad_data/generators/geometry/foundations_strategy.py`
- `src/olympiad_data/generators/geometry/circle_strategy.py`
- `src/olympiad_data/generators/geometry/synthesis_strategy.py`
- `src/olympiad_data/generators/geometry/missing_topics.py`
- tests under `tests/generators/` and `tests/certification/` relevant to
  stages 9-11.

Required repairs:

- increase question frames for worst stages: `9.5`, `9.9`, `10.2`, `10.6`,
  `11.1`, `11.2`, `11.9`, `11.10`, `11.13`;
- add theorem precondition branches:
  - valid vs invalid cyclic;
  - tangent vs secant;
  - parallel vs non-parallel;
  - similar triangles with correct vs rejected side correspondence;
  - Ceva/Menelaus sign/ratio edge branches;
- add auxiliary construction branches where already mathematically safe:
  - draw parallel;
  - drop altitude;
  - extend line;
  - introduce midpoint/circle center;
- keep traces symbolic and compact.

Do not:

- add long natural-language geometry explanations inside traces;
- add unverified geometry theorem claims;
- make fake “branch” labels while all steps remain identical.

#### Proof/Formal/Combinatorics Agent

Scope:

- `src/olympiad_data/generators/formalization_bridge.py`
- `src/olympiad_data/generators/mixed_assembly.py`
- `src/olympiad_data/generators/combinatorics/deep_strategy.py`
- any Stage 18-20 oracle tests.

Required repairs:

- remove or reduce strategy-name leakage in traces:
  - especially `recognize: strategy=...`;
  - replace with observable signals/preconditions/branch facts.
- Stage 18:
  - add proof atom variants;
  - add rejection/precondition branches;
  - vary operation sequence, not only question text.
- Stage 19:
  - make 2-4 lemma assemblies real;
  - vary dependency graph shapes:
    - chain: `L2 <- L1`;
    - fork: `L2 <- {L0,L1}`;
    - independent lemmas then merge;
    - contradiction branch;
  - add domain-crossing assemblies where validators already support them.
- Stage 20:
  - Burnside/Polya: vary rotation/fixed-point branches;
  - Hall: success branch, deficient subset branch, boundary branch;
  - graph feasibility: impossible degree, parity repair, construction witness;
  - Catalan/reflection: legal path vs bad path rejection;
  - bijection: forward-map, inverse-map, collision/surjection check;
  - multi-lemma assembly: at least 4 graph shapes.

Do not:

- weaken combinatorics certification;
- add theorem families without oracle support;
- make every stage a long proof. Add length only where it removes magic.

### Metrics to Improve

Before patching, use:

```bash
PYTHONPATH=src .venv/bin/python scripts/audit_trace_diversity.py \
  --stages 9-11,18-20 \
  --samples-per-substage 200 \
  --out Ai-notes/07-03-2026/Trace-Diversity-Closure/audits/pass2_before
```

After patching:

```bash
PYTHONPATH=src .venv/bin/python scripts/audit_trace_diversity.py \
  --stages 9-11,18-20 \
  --samples-per-substage 200 \
  --out Ai-notes/07-03-2026/Trace-Diversity-Closure/audits/pass2_after
```

Required improvement:

- top trace dominance materially reduced in touched stages;
- trace signature counts increase in the worst stages;
- question frames increase where they were 1-3;
- no new generator errors;
- strategy-leak warning count reduced.

Do not require every warning to disappear in one pass. Require evidence that
the band moved in the right direction.

### Tests

Run at minimum:

```bash
PYTHONPATH=src .venv/bin/python -m pytest -q \
  tests/generators/test_stage20_burnside_polya.py \
  tests/generators/test_stage20_graph_coloring.py \
  tests/generators/test_stage20_generating_functions.py \
  tests/certification/test_stage20_combinatorics_oracles.py \
  tests/certification/test_combinatorics_oracles.py \
  tests/scripts/test_audit_trace_diversity.py
```

Also run any focused tests for geometry/stage 18/19 that exist. Discover them
with:

```bash
rg -n "stage9|stage10|stage11|stage18|stage19|geometry|formal|mixed_assembly" tests
```

If focused tests pass, run:

```bash
PYTHONPATH=src .venv/bin/python -m pytest -q tests/generators tests/certification tests/scripts
```

If time allows, run full suite:

```bash
PYTHONPATH=src .venv/bin/python -m pytest -q
```

## Pass 3: Proof/Formal/Post-IMO Repair

Only continue here if Pass 1 and Pass 2 are stable.

Targets:

- stages `21-24`
- stages `29-30`
- stages `38-40`

Required themes:

- Stage 21 geometry synthesis:
  - theorem dependency variants;
  - auxiliary construction variants;
  - valid/reject precondition branches.
- Stage 24 formal bridge:
  - formal atom branch variety;
  - rejection branches;
  - varied dependency graphs.
- Stages 29-30:
  - formal/IMO-lite multi-shape traces;
  - avoid one template per substage.
- Stages 38-40:
  - identity/inverse/subgroup/coset/quotient/ring edge cases;
  - witness vs failure branches;
  - zero divisor/unit/ideal branches where relevant.

Verification:

```bash
PYTHONPATH=src .venv/bin/python scripts/audit_trace_diversity.py \
  --stages 21-24,29-30,38-40 \
  --samples-per-substage 200 \
  --out Ai-notes/07-03-2026/Trace-Diversity-Closure/audits/pass3_after
```

Run focused tests for touched domains plus full `tests/generators
tests/certification tests/scripts`.

## Pass 4: Broad Edge/Branch Enrichment

Only continue here if Pass 1-3 are stable and there is enough time.

Targets:

- stages `6-8`
- stages `12-17`
- stages `22-23`
- stages `31-37`

Required themes:

- Stage 6:
  - targeted edge enrichment only; many substages are already decent.
  - focus on zeros, ones, sign flips, magnitude boundaries, degenerate
    equations, denominator/domain cases.
- Stage 8/22/23:
  - non-coprime CRT compatible/incompatible;
  - valuation edge cases;
  - primality traps;
  - modulus boundary cases.
- Stage 12-17:
  - first-move distractors;
  - equality/attainment branches;
  - sign-domain branches;
  - hidden-structure distractors.
- Stage 31-37:
  - distribution-family branches;
  - singular/rank/nullspace/eigen cases;
  - boolean normal forms/equivalence/rejection;
  - calculus/ML bridge boundary cases.

Verification:

```bash
PYTHONPATH=src .venv/bin/python scripts/audit_trace_diversity.py \
  --stages 6-8,12-17,22-23,31-37 \
  --samples-per-substage 200 \
  --out Ai-notes/07-03-2026/Trace-Diversity-Closure/audits/pass4_after
```

## Final Reporting Requirements

At the end of the /goal loop, write:

```text
Ai-notes/07-03-2026/Trace-Diversity-Closure/GOAL_RESULTS.md
```

Include:

- exact files changed;
- exact audits run;
- before/after warning counts for touched bands;
- top-trace dominance before/after for worst stages;
- tests run with exact pass/fail counts;
- what was not verified;
- remaining highest-risk bands.

Do not write a victory summary without numbers.

## Suggested Stop Points

Stop after Pass 1 if:

- bundle audit support is harder than expected;
- tests fail in unrelated ways that require broad debugging;
- run-config bundle interactions are unclear.

Stop after Pass 2 if:

- central IMO repairs are implemented and audited;
- tests pass;
- remaining work is clearly Pass 3/4 scale.

Continue only if:

- the audit tool remains stable;
- focused tests are green;
- changes are still local and reviewable.
