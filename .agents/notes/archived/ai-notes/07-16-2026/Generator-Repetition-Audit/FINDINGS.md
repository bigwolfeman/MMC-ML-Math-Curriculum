# Generator-Repetition Audit — Baseline Findings (for review)

**Date:** 2026-07-16 · **Scope:** read-only. **No generator implementation was modified.**
This document surfaces findings for review, as instructed. Raw evidence lives in
`findings.jsonl` (one row per finding), machine summary in `summary.json`, ranked
human report in `report.md`.

## What ran

| | |
|---|---|
| Command | `python scripts/audit_generator_repetition.py parallel.num_workers=6 wandb.mode=online` |
| Runtime | **6.56 s** (6 workers) |
| Exit code | **1** (severity gate: 90 findings ≥ CRITICAL, allowed 0) |
| Stages audited | **885** (composed production curriculum) |
| Generators audited | **945** |
| Problem-type surfaces | **4,585** forced + **945** unforced-mixture |
| Samples generated | **155,400** (0 generation errors, 0 format errors) |
| Certification | 33,180 attempted, **33,168 accepted / 12 rejected**; levels C0–C4 exercised |
| W&B run | `wandb/run-20260716_021351-2gcmi8y5` (project `Generator-Repetition-Audit`) |

Enumeration is through the **actual production registry + composed curriculum**
(`compose_schedule_fragments` over `configs/curriculum/stage1_joint_then_full.yaml`),
not source grep. Determinism is inherited from the same `_generate_problem` /
`_sample_seed` primitives training uses; findings are **byte-identical across
worker counts** (verified 1 vs 4 vs 3).

## Findings by detector

| Detector | Count | Confidence this class is a *bug* |
|---|---|---|
| `repeated_full_trace` | 9,548 | **Mixed** — real for large families, expected for tiny solution spaces |
| `repeated_full_question` | 9,061 | Mixed |
| `repeated_question_trace_pair` | 8,863 | Mixed |
| `low_unique_trace_ratio` | 8,230 | Mixed |
| `dominant_template` | 5,650 | Low (structural, often expected) |
| `low_unique_question_ratio` | 3,703 | Mixed |
| `requested_type_ignored` | 1,695 | **Needs triage** (338 generators) |
| `step_count_violation` | 1,584 | Medium |
| `semantic_noop` | 1,159 | Info only (never a bug by policy) |
| `declared_type_never_produced` | 339 | Medium |
| `nonadjacent_exact_duplicate_line` | 194 | **High** |
| `adjacent_exact_duplicate_line` | 180 (90 raw-CRITICAL) | **High — same class as the 5.5.x bug** |
| `non_deterministic_generation` | 10 | **High** |
| `contract_violation` | 4 | **High** |
| `certification_failure` | 2 | **High** |

## Highest-confidence issues (recommend fixing first)

### 1. Adjacent duplicate trace lines — 46 generators (the motivating bug class)

The exact pathology that motivated this audit (5.5.1/5.5.2 emitting repeated
symbolic lines) exists in **46 other generators across 46 stages**. Verified
real, e.g. stage `2.31` `pemdas_negative_2z` sample 16 ends:

```
[10] $= 408,030$
[11] $= 408,030$     ← adjacent byte-identical duplicate
```

Most-affected generators (findings count): `alg_frac_coeff` (6), `alg_dec_coeff`
(5), `stage70_policy_improvement_70_3` (5), `trig_radian_triangle_bridge_10_11`
(4), `decimal_pemdas_parens` (3), `alg_mdist_single_lg` (3),
`algebra_modeling_6_21_1` (3), `mass_points_11_10` (3), then PEMDAS/decimal/
algebra/geometry generators with 1–2 each. Full list: filter
`findings.jsonl` on `detector == adjacent_exact_duplicate_line && severity == CRITICAL`.

### 2. Non-deterministic generation — negative-mixed / PEMDAS-negative family

10 findings: `2.27/negative_mixed_2v`, `2.28/pemdas_negative_2w`,
`2.29.2/negative_mixed_2.29.2`, `2.29.3/…`, `2.30.2/…`, `2.30.3/…`,
`2.31/pemdas_negative_2z`, `2.32/pemdas_negative_2za`. Regenerating an identical
seed yields different output → these ignore the seeded RNG. A reproducibility
hazard for shard determinism and this audit alike.

### 3. Contract violations — double-distribution zero-offset family

4 findings: `5.6.3/alg_mdist_double_sm`, `5.6.4/alg_mdist_double_lg`. The
`*_zero_offset` types do **not** surface the `+0/−0` offset line (the seeded
contract, mirroring the 5.5 fix). Same latent defect as the original bug, in the
double-distribution variant.

### 4. Certification rejections — stage 14.14

2 findings (12 sample rejections): `14.14/existence_uniqueness_fe_14_14` types
`core` and `unique` achieve only `C0_shape_valid` but require `C2_proof_leaf`
(`exact_algebra_oracle: unknown`). Consistent with the known FALSE-THEOREM
uniqueness issue at 14.14.

## Needs triage (not yet confirmed bug vs. expected)

- **`requested_type_ignored` (338 generators).** Forcing `problem_type=X` yields a
  different `produced_type`. Some are real mis-routing; some are likely internal
  label remapping (e.g. `imo_lite_*_30_*` request one type, consistently produce
  another). Each generator needs a one-line check of whether the produced label
  is intended.
- **`repeated_full_trace` / `low_unique_trace_ratio` (large counts).** Real for
  broad families, but a problem type with a genuinely tiny solution space (e.g.
  "equiangular triangle → 60°") legitimately has one canonical trace. Rank by
  `repetition_rate` and cross-check the type's intended cardinality.

## Exclusions (reported, not silently skipped)

- **Bundle/aggregate stage:** `bundle.stage1_joint_prior_v1` (schedule-level, not
  sampled directly).
- **Reserved skeleton parents:** 24, 25, 26, 27 (config `reserved_parent_stages`).
- **Deprecated stages (24):** `2.11, 2.12, 2.16, 2.17, 2.18, 2.29, 2.30, 3.1,
  3.13, 3.15, …` (full list in `summary.json.exclusions`).
- **Registered-but-not-in-production (267):** substages registered but absent from
  the composed schedule (full list in `summary.json`).

## What was NOT verified

- I spot-checked **1 of 90** CRITICAL duplicates against its regenerated trace and
  confirmed it real; I did **not** hand-verify all 90, nor triage every HIGH/MEDIUM
  finding into true-bug vs. expected-low-diversity.
- The `contract_violation` detector only covers the **explicitly seeded** offset
  family (`*_positive_offset` / `*_zero_offset`); it does **not** attempt general
  semantic contract inference across the other 900+ generators.
- Certification ran with `use_z3=True` but only a deterministic **6-sample subsample
  per surface** (33,180 of 155,400) — a generator could harbor a rare cert failure
  outside the subsample.
- No fix was applied or validated — this is a surfacing pass only.

## Reproduce

```bash
# Full production audit (writes summary.json / findings.jsonl / report.md here):
python scripts/audit_generator_repetition.py

# Scoped to specific stages, no W&B:
python scripts/audit_generator_repetition.py 'curriculum.stages=[5.5.1,5.5.2]' wandb.mode=disabled

# Tests:
pytest tests/audit/test_generator_repetition.py -v
```
