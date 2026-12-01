# Duplicate-line fixes — resolution report

Follow-up to `FINDINGS.md`. Goal: resolve the *seriously duplicated* generators —
the ones emitting byte-identical trace lines from a **no-op / restatement step**
(the same bug class as the original Stage 5.5.1/5.5.2 regression).

## Result (full production audit, 885 stages, 155,400 samples)

| Metric | Before | After |
|---|---|---|
| **Restatement-class exact-dups** (no-op step → identical line) | **164** | **0** |
| CRITICAL findings (adjacent exact dups) | 90 | 25 *(all flagged-class)* |
| Flagged-class exact-dups (carry / long-division / coincidental) | 210 | 182 |
| Certification rejected | 12 | 12 *(unchanged — pre-existing 14.14)* |
| Generation errors | 0 | 0 |
| Step-count violations | 1584 | 1580 *(net improved)* |

Restatement-class dups are **0** across 5 independent seeds (1, 42, 777, 2024,
20260716) at 120–160 samples/type. Test suites: `pytest tests/generators/
tests/audit/ tests/certification/` → **978 passed** (0 failures); fraction
subset re-run 33 passed. Every fix preserves the answer (verified by the z3
certifier — 0 new rejections).

## What was fixed — 41 generators, restatement/no-op class

Technique catalogue (all mirror the `algebra/pre_algebra.py` reference):
explicit-unit (`1x`), explicit-zero (`+ 0`), enforce a non-degenerate parameter,
drop a genuine no-op step (only when `min_steps` still met), split one step into
two genuine steps, or make the penultimate line show the real (reduced/evaluated)
value. **No no-op padding lines were ever added.**

- **`algebra/pre_algebra.py` (8):** `alg_two_step_sm/lg` (unit-coeff `1x` + forbid
  already-solved `b=0`), `alg_mdist_single_lg` (explicit `+0`; nonzero combined
  constant), `alg_mdist_double_sm/lg` (unit `1x` on combine + isolate lines),
  `alg_frac_coeff`/`alg_dec_coeff` (nonzero const for const-bearing types; no-op
  simplify/reorder guards), `alg_sub_quad_lg` (distinct `x²` monomial when x∈{0,1}).
- **`algebra/` others (7):** `alg_absval_ineq`, `alg_inequality_linear`,
  `alg_log_equations`, `alg_foil_general`, `alg_system_elim`,
  `completing_square_leading`, `compound_ineq_and`.
- **`algebra/` bridges (7):** `rational_function_features`, `func_inverse_linear`,
  `piecewise_solve` (+ non-trivial branch fix in `_make_piecewise_parts`),
  `geom_series`, `strategy_substitution_7_1`, `algebra_modeling_6_21_1`,
  `multi_branch_fe_parameters_14_15`.
- **`geometry/` (10):** `tangent_chord_angle_10_3`, `chord_intersection_power_10_4`,
  `radical_axis_power_10_7`, `coordinate_set_notation_bridge_11_17`,
  `hyperbolic_disk_half_plane_64_8`, `similar_triangle_ratio_9_5`,
  `area_ratio_common_height_9_6`, `trig_radian_triangle_bridge_10_11`,
  `mass_points_11_10`, `vector_matrix_geometry_bridge_11_19`. (Geometry fixes make
  the penultimate line a genuine computation — e.g. `2×x=15 → x=15/2`, explicit
  matrix dot-products — rather than dropping, improving signal.)
- **`arithmetic/substage_basic.py` (1):** `pemdas_negative_2z` (compute→result).
- **`decimals/pemdas_and_negative.py` (1):** `decimal_pemdas_mixed_2op` (÷1 no-op →
  real divisor).
- **`fractions/advanced_v2.py`, `core_v2.py`, `reasoning/fractions.py` (5):**
  `fraction_multistep_2op_addsub/_3op/_parens` (dedupe identical operand
  reductions), `mixed_number_add_sub` (distinct operands), `mixed_number_mul_div`
  (dedupe identical converts).
- **`number_theory/strategy.py` (1):** `diophantine_family_8_6` (non-degenerate
  scale so the check ≠ Bezout line).
- **`optimization/numerical_sequential.py` (1):** `stage70_policy_improvement_70_3`
  (`argmax_a Q` derivation distinct from the `pi_new` answer).

## What was NOT fixed — flagged for your decision (23 generators, ~182 dups)

These are byte-identical lines that **faithfully represent genuinely-repeated
identical sub-computations**, not no-op restatements. "Fixing" them means altering
the trace *format*, a curriculum-design call — not a clear bug:

1. **Carry / borrow vectors** (`C:000`, `B:0111`) — `pemdas_1_2digit_*`,
   `pemdas_3_4digit_*`, `decimal_negative_pemdas`, `decimal_pemdas_add_sub_chain`,
   `fraction_3digit_denom_mul_div_3d_num`. Two additions with the same carry
   pattern legitimately emit the same vector. This is the heavily-optimized Stage-2
   carry notation (cut convergence 5×); changing it risks regression.
2. **Long-division digit steps** (`9 ÷ 9 = 1, 9 × 1 = 9, 9 − 9 = 0`) —
   `division_3div1_2k1`, `division_3div2_2k2`, `division_4digit_2m`,
   `pemdas_negative_2za`, `decimal_div_4_4_5`, `decimal_pemdas_{parens,mul_first,3op_full}`,
   `pemdas_1_2digit_3`. Dividing e.g. 999÷9 genuinely repeats `9÷9=1`; the only way
   to make lines distinct is to add a position/place marker (a format change).
   (`decimal_pemdas_mixed_2op` and `pemdas_negative_2z` had their *restatement* dup
   fixed but retain their co-resident long-division/carry dups.)
3. **Coincidental equal values** — `negative_fraction_mixed_2op/_small/_3op`
   (two different sub-expressions coincidentally hit the same gcd/lcd/value),
   `decimal_compare_large/small` (two digit positions with equal digits →
   `$5 = 5$` twice), `fraction_multistep_*` bare `= X` lines. Each step is a genuine
   distinct comparison/computation; the identity is coincidental.

**Options for the flagged class** (your call): (a) leave as-is (faithful, low-SNR);
(b) add a position/place index to long-division and carry lines; (c) dedupe
coincidental equal-value lines. The audit's severity gate counts these, which is
why it still reports 25 CRITICAL — those are exclusively this flagged class. If you
want the gate green on flagged items, exclude them via a `contract_rules`-style
allowlist rather than editing the arithmetic format.

## Verify

```bash
pytest tests/generators/ tests/audit/ -q
python scripts/audit_generator_repetition.py            # full audit
# post-fix outputs: Ai-notes/07-16-2026/Generator-Repetition-Audit/post-fix/
```

## Not verified
- No training run against the new traces (SNR/convergence impact unmeasured).
- The flagged-class classification is a judgment call (faithful-vs-bug); the
  position-marker fix for long-division/carry was deliberately not attempted.
- Certification was subsampled (6/surface); a rare cert issue outside the subsample
  could exist, though 978 tests + 5-seed audit found none.
