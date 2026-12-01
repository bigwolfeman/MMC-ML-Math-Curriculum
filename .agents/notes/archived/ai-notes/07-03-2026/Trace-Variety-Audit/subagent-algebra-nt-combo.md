# Algebra / Number Theory / Combinatorics Variety Audit

Date: 2026-07-03

Scope:
- Owned parent stages: 6, 7, 8, 12, 13, 14, 15, 16, 20, 22, 23.
- Sampled via `SUBSTAGE_CONFIGS` and `GeneratorRegistry.for_stage(substage)`.
- Deterministic sample seeds: `0..11` per substage.
- Total sampled substages: 219.

## Summary

This pass confirms the maintainer's concern: certification is not the same thing as
variety. The strongest immediate defect in this band was not answer correctness;
it was repeated question surfaces and repeated proof skeletons.

I repaired the most local low-risk defect: Stage 8 and Stage 16/23 number-theory
question prompts had too few frames, and several proof-family substages emitted
identical raw questions across deterministic seeds. I only changed question
surface banks. I did not spin scratchpad/proof traces.

## Files Changed

- `src/olympiad_data/generators/number_theory/strategy.py`
  - Added a compact `_question(...)` helper.
  - Added prompt-frame banks to all Stage 8 substages.
  - Preserved trace bodies and answer logic.

- `src/olympiad_data/generators/number_theory/theorem_families.py`
  - Added missing third prompt frames to non-coprime CRT and modular gcd gates.
  - Made Euler/Fermat/Wilson, multiplicative functions, quadratic residues, Pell,
    sum-of-two-squares, exponential Diophantine, p-adic, recognition, CRT graph,
    descent, second-root, and multi-lemma assembly question surfaces vary.
  - For `23.2`, replaced random prompt selection with a deterministic
    parameter-derived selector so a single-branch substage still gets multiple
    normalized frames.

## Audit Before Repair

Initial deterministic audit over 219 owned substages produced 210 warnings under
the conservative metric. Many were expected edge warnings from only 12 samples,
but several were real prompt-surface defects.

Most relevant low-frame counts before repair:

| Stage | Low-frame substages | Notes |
| --- | ---: | --- |
| 6 | 11 / 82 | Old slot-template surfaces such as `{{COMPUTE_QUERY}}` and `{{SOLVE_QUERY}}`. |
| 8 | 7 / 7 | Every Stage 8 substage had only 1-2 normalized question frames. |
| 16 | 10 / 18 | Several theorem-family substages had static prompts. |
| 23 | 12 / 12 | Inherited proof-family prompts were frequently static. |

Representative examples before repair:

- `8.5`: `Find $n \pmod{54}$ if $54\mid 15(n-2)$.`
- `8.6`: `Solve in integers: $100x+1,000y=354$.`
- `16.11`: `Select the legal Euler/Fermat/Wilson move and compute or reject it.`
- `16.16`: `Analyze the bounded exponential Diophantine equation.`
- `16.17`: `Check the p-adic edge case before applying a valuation theorem.`
- `23.12`: `Assemble a two-lemma number-theory proof.`

## Audit After Repair

After repair, re-auditing Stage 8/16/23 with the same deterministic rule left
only three low-raw-count warnings:

| Stage | Generator | Raw Q | Frames | Trace Sigs | Interpretation |
| --- | --- | ---: | ---: | ---: | --- |
| 16.18 | `nt_recognition_distractors_16_18` | 3 | 3 | 3 | Acceptable for now: exactly three semantic recognition branches. |
| 23.3 | `crt_compatibility_graph_23_3` | 3 | 3 | 2 | Acceptable for now: three question frames, two compatibility branches. |
| 23.12 | `nt_multi_lemma_assembly_23_12` | 3 | 3 | 2 | Acceptable for now: three question frames, two assembly branches. |

Stage 8 no longer appears in the low-frame warning list.

Owned-band summary after repair:

| Stage | Substages | Low Frame | Low Raw | Low Trace Sig | No 0 in 12 | No abs(1) in 12 | No big/border in 12 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 6 | 82 | 11 | 0 | 0 | 47 | 16 | 6 |
| 7 | 7 | 0 | 0 | 0 | 0 | 0 | 0 |
| 8 | 7 | 0 | 0 | 2 | 1 | 0 | 0 |
| 12 | 16 | 0 | 0 | 8 | 2 | 1 | 0 |
| 13 | 16 | 0 | 0 | 10 | 0 | 0 | 0 |
| 14 | 16 | 0 | 0 | 1 | 1 | 0 | 0 |
| 15 | 18 | 0 | 0 | 9 | 0 | 0 | 0 |
| 16 | 18 | 0 | 1 | 7 | 4 | 1 | 1 |
| 20 | 15 | 0 | 15 | 15 | 9 | 0 | 0 |
| 22 | 12 | 0 | 0 | 12 | 0 | 0 | 0 |
| 23 | 12 | 0 | 2 | 7 | 2 | 1 | 1 |

## Remaining Weak Areas

### Stage 6

Stage 6 still has 11 substages with fewer than 3 normalized question frames:

- `6.2.1` `alg_foil_basic`
- `6.3.2` `alg_factor_trinomial_pos`
- `6.3.6` `alg_factor_cubes`
- `6.9.3` `alg_exp_mixed`
- `6.9.4` `alg_exp_lg`
- `6.10.1` `alg_log_basic`
- `6.10.4` `exp_eq_integer`
- `6.10.5` `exp_eq_log`
- `6.11.2` `alg_radical_simplify`
- `6.11.4` `alg_rationalize`
- `6.15.2` `arith_series`

Stage 6 also relies heavily on slot templates such as `{{COMPUTE_QUERY}}`,
`{{SOLVE_QUERY}}`, and `{{SIMPLIFY_QUERY}}`. Those may be spun downstream, but
the generator-level surface is still shallow compared with stages 2-4. This
needs a separate focused pass because Stage 6 spans 82 substages and old/new
generator styles are mixed.

### Stage 12/13/15/20/22 Trace Skeletons

The later strategy/proof stages often pass question-surface variety but still
have low trace-signature variety. Some of that is acceptable high-SNR
canonicalization, but several clusters look too templated:

- Stage 12 expanded algebra substages such as `12.9`, `12.12`, `12.13`,
  `12.15`, `12.16` emit highly generic traces.
- Stage 13 expanded inequality substages often say variants of
  `decide the legal inequality leaf` and reuse the same proof skeleton.
- Stage 20 has 15/15 low-raw and low-trace-signature warnings under this metric;
  it needs a real combinatorics pass, not just question spinning.
- Stage 22 has 12/12 low-trace-signature warnings. It likely needs more branch
  and lemma-graph variety while keeping proof atoms canonical.

### Edge Coverage

The 12-seed audit is not a proof that edges are absent, but it highlights where
edge weighting may be too weak:

- Stage 6: 47/82 substages did not surface `0` in 12 samples; 16/82 did not
  surface `abs(value)=1`.
- Stage 20: 9/15 substages did not surface `0` in 12 samples.
- Stage 16/23: a few theorem-family substages still miss one of `0`, `1`, or
  magnitude borders in 12 samples.

These should be handled with explicit edge-family lanes rather than relying on
uniform random draws.

## Commands Run

Initial full owned-band audit:

```bash
PYTHONPATH=src python - <<'PY'
# sampled all owned substages with seeds 0..11 and reported low-frame,
# low-raw, low-trace-signature, and edge-marker warnings
PY
```

Focused Stage 8/16/23 post-repair audit:

```bash
PYTHONPATH=src python - <<'PY'
# re-sampled Stage 8/16/23 with seeds 0..11
# result after final patch: WARNINGS 3
PY
```

Focused tests:

```bash
PYTHONPATH=src pytest -q \
  tests/generators/test_stage8_number_theory_strategy_generators.py \
  tests/generators/test_stage16_23_number_theory_expansion.py \
  tests/certification/test_number_theory_oracles.py
```

Result:

```text
40 passed, 2 warnings in 0.78s
```

## Not Verified

- I did not run the full test suite in this scoped pass.
- I did not patch Stage 6 because the defect is broad and mixed with downstream
  slot spinning; it needs its own pass.
- I did not patch Stage 20 or Stage 22 trace skeletons because that should be a
  semantic branch/lemma-graph repair, not question prose spinning.
- I did not certify that 12-sample edge absence means true generator absence;
  those are weighting warnings, not proof of impossibility.
