# Stage 5-12 Diversity Recon

Date: 2026-07-04

## Verification Surface

- Static raw-template audit:
  - Command: `PYTHONPATH=src .venv/bin/python scripts/audit_trace_diversity.py --stages 5-12 --samples-per-substage 300 --out /tmp/stage5_12_diversity_recon_300`
  - Result: `audited 181 substages, 54300 samples, 0 stages with warnings`
- Stricter local audit:
  - 120 samples per substage.
  - Applied `WordSpinner` before question-frame counting.
  - Counted spun question frames, trace skeletons, problem types, top trace dominance.
- Training-path check:
  - `ShardManager` and `SyntheticDataset` spin problems before formatting.
  - Raw `{{COMPUTE_QUERY}}` / `{{SOLVE_QUERY}}` slots in generator output are not a main shard-training leak.
  - Old `olympiad_data.training.trainer` can still use raw `question_template` if called without a formatter; that path should not be used for current training.

## Natural-Sample Baseline

Natural AMC/AIME-style samples are not just symbolic drills. Their common surface patterns include:

- Word/context wrappers around otherwise simple algebra.
- Multiple givens that require selecting the relevant invariant or theorem.
- Distractor answer choices or tempting first moves.
- Composite asks such as "find a sum/count/maximum" after solving a hidden subproblem.
- Geometry with diagram-like configuration language and nontrivial theorem selection.
- Number theory prompts that mix divisibility, modular residue, factorization, and counting language.

Sources checked for baseline shape:

- MAA AMC page: AMC 10 covers elementary algebra, basic geometry, elementary number theory, probability; AMC 12 covers the full high-school curriculum excluding calculus.
- 2024 AMC 10A PDF metadata/instructions: official MAA contest PDF, 25 multiple-choice problems, no calculators, diagram warning.
- Local Morpheus AIME-style plugin banks: useful for shape mining only; not trusted for answer correctness because several comments/answers are visibly inconsistent.

## Highest-Risk Substages

These are not necessarily "bad"; they are where I would inspect and expand first because the strict audit sees low trace skeleton count or high top-template dominance.

| Stage | Parent | Spun Q Frames | Trace Skeletons | Problem Types | Top Trace | Read |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| 8.3 | 8 | 9 | 4 | 3 | 33% | GCD / Euclidean structure is too narrow. Needs more natural gcd contexts, divisor counts, line-lattice gcd, invariant variants. |
| 8.4 | 8 | 45 | 4 | 4 | 25% | Valuation traces share one skeleton. Needs factorial valuations, trailing zeros, divisibility of binomial-like products, min/max exponent asks. |
| 12.15 | 12 | 11 | 4 | 4 | 25% | Algebraic invariant stage is almost one residue-preserving move family. Needs parity, modular class, sign, degree, symmetric invariant variants. |
| 11.5 | 11 | 73 | 4 | 1 | 28% | Section-ratio geometry has good question spin but one semantic family. Needs external section, midpoint/endpoint recovery, signed ratios, coordinate/prose variants. |
| 6.21.1 | 6 | 11 | 5 | 11 | 27% | Modeling has many problem types but only a few algebraic skeletons. Natural word wrappers should be richer. |
| 6.22.2 | 6 | 8 | 6 | 6 | 25% | Sigfig/measurement stage is narrow. Needs unit contexts, mixed precision, exact-vs-measured contrast, rounding-boundary traps. |
| 6.15.3 | 6 | 10 | 6 | 5 | 20% | Geometric sequence is low surface diversity. Needs missing term/ratio/index/sum contexts. |
| 6.15.4 | 6 | 8 | 6 | 5 | 20% | Geometric series is low surface diversity. Needs finite/infinite, ratio -1/0/1, word contexts, reverse solve. |
| 6.19.1 | 6 | 11 | 6 | 5 | 30% | Discriminant parameter cases are useful but templated. Needs integer-root, no-real, tangent/intersection, repeated-root contexts. |
| 6.10.5 | 6 | 18 | 6 | 9 | 33% | Log-symbolic exponential equations remain "take log" variants. Needs base constraints, reciprocal/decimal/scientific values, natural log contexts. |
| 6.21.2 | 6 | 11 | 8 | 5 | 32% | Exponential modeling has mostly one substitute-round path. Needs solve-for-time/rate/principal and compare models. |
| 6.8.2 | 6 | 24 | 8 | 6 | 28% | Rational equations are narrow. Needs excluded solutions, zero numerator, negative denominators, no-solution gates. |

## Secondary Watch List

These have acceptable question spin but still risk semantic sameness under repeated graduation evals:

- Stage 6 factoring block: `6.3.1` through `6.3.7`, especially `6.3.7` with top trace 43%.
- Stage 6 logarithm block: `6.10.1` through `6.10.4`, mostly low-branch log/exponent manipulation.
- Stage 6 radical/symbolic block: `6.11.2`, `6.11.3`.
- Stage 6 function inverse/rational expression block: `6.14.2`, `6.7.1`.
- Stage 5 evaluation and literal-equation block: `5.1.2`, `5.1.3`, `5.8.1`.
- Geometry foundations/circle stages `9-11`: many have exactly 8 trace skeletons because we intentionally built 8 lanes. That may be enough for theorem atom onboarding, but it is thin compared with natural geometry prose.

## Natural-Sample Coverage Gaps

Comparing against contest-style question shapes, the biggest missing surfaces in 5-12 are:

1. Word-problem wrappers for algebraic drills.
   - Stage 5/6 are strong at symbolic manipulation, weaker at natural "find the requested quantity after modeling" surfaces.

2. Reverse-direction asks.
   - We often ask "compute from parameters"; natural problems ask for a parameter, count, maximum, minimum, or condition that makes a property true.

3. Distractor-aware multiple-choice structure.
   - AMC-style prompts often hide common wrong answers. We rarely include trace atoms that identify/reject tempting wrong first moves before Stage 17.

4. Composite but still pre-IMO problems.
   - Natural samples combine two school-algebra facts: e.g. solve a hidden system then compute a derived expression; use a sequence fact then a modular/last-digit answer.

5. Diagram/configuration language in geometry.
   - Stages 9-11 are mathematically useful but often expose the theorem directly through canonical givens.

6. Parameter edge cases as first-class branches.
   - We cover 0/1/boundary values in many places, but often as numeric variants of one skeleton rather than distinct semantic cases.

## Recommended Next Work Order

1. Stage 8 number theory (`8.3`, `8.4`, then `8.1/8.2/8.5/8.6`).
   - These are soon after Stage 7 and have low trace-skeleton counts.

2. Stage 6 log/sequence/modeling cluster.
   - `6.10.*`, `6.15.*`, `6.19.1`, `6.21.*`, `6.22.*`.
   - This is likely the largest near-term training risk.

3. Stage 5 naturalization pass.
   - Add word/context variants while preserving high-SNR traces.
   - Especially formula substitution, literal equations, functions/domain, slope relations.

4. Stage 9-11 geometry naturalization.
   - Add configuration/prose variants and more theorem-selection distractors.
   - Keep traces compact; do not prose-spin trace internals.

5. Stage 12 invariant/strategy bridge.
   - `12.15` first, then low-skeleton Stage 12 variants.

## Important Caution

The current diversity audit is useful but not sufficient. It normalizes numerical variation and catches obvious collapse, but it does not measure "how many samples before the model has seen all meaningful moves."

Needed next audit:

- Semantic novelty curves per substage.
- Natural-sample archetype mapping.
- Edge-case coverage counts by semantic role, not just by numeric occurrence.
- Trace-op n-gram collapse detection.
- Per-stage "effective sample count" estimate.

