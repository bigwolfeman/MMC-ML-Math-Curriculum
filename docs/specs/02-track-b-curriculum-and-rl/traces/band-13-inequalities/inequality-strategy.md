# Trace family: algebra.inequality_strategy

Status: migrated to [STYLE.md](../STYLE.md) v2.1 (2026-09-26, W2A; v2 by G3); the lint result is in §11.

Spec: [Spec 02](../../../02-track-b-curriculum-and-rl.md). Contract: [STYLE.md](../STYLE.md). Pilot author: Design-07-inequalities (2026-09-25). Standardized by: Std-13 (v1), G3 (v2, 2026-09-26). Measured at `3aecfb7` plus the working tree, SmolLM2-135M tokenizer.

Op lanes: migrated

The 16 lanes are Lean op lanes (Spec 03 T-604, W-GEO, 2026-10-01; the
extremum ops of `ops/lean_geometry.py`). An op takes the objective and the
constraint as the math spans the question writes, where the transcriber
reads them, and checks their shape before it writes a statement (a sorted
triple, a negative interval for `1/x`, a perfect square for AM-GM, no cross
term in a completed square). The witness comes from the question's numbers,
never from the guess. 13.2 (Engel form, `x^2/a`) and 13.6 (a sum stated in
words) take numbers: the transcriber reads no span there. For every draw of
seeds 1-400 the record is byte for byte the template lane's.

A **trace family** is a set of substages whose tool record has the same shape up
to parameters (digit counts, value ranges). One family, one file. Every record,
program and proof in this file is checked by
`./.venv/bin/python scripts/trace_design/lint_records.py <this file>`; a file is
done only when that command prints `SUMMARY PASS`.

This family settles how a **bound answer** ("the minimum of f is 12") becomes a
Lean theorem that states the value: `IsLeast S v` or `IsGreatest S v` over the
set `S = {v : T | ∃ vars : T, conds ∧ v = f}` (STYLE.md §5.4 pinning form 2).
`IsLeast S v` is Mathlib's `v ∈ S ∧ v ∈ lowerBounds S`: a point attains the value
and no point goes below it, with the value written once. The equality point is
the witness in the proof, not a second hole. A value set too low fails the
witness step; a value set too high fails the bound step (the controls in §5).

## 1. Substages covered

The module is `src/olympiad_data/generators/algebra/inequality_strategy.py`: 8
substages, 8 generator classes, 16 lanes. Every lane asks for an attained
extremum and answers with its value (an integer or `p/q`). All 8 substages are
in this one family and the module is not split.

| id | name | generator | lanes | how it differs from the others |
|---|---|---|---|---|
| 13.1 | AM-GM direct | `am_gm_direct_13_1` | `positive_reciprocal_minimum` (x + k/x), `weighted_am_gm_minimum` (2x + m³/x²), `ratio_pair_minimum` (x/y + y/x + c) | division in f; the proof clears the denominator (`field_simp`) |
| 13.2 | Cauchy, Engel form | `cauchy_engel_13_2` | `weighted_two_variable_minimum`, `three_variable_engel_minimum` | 2 or 3 variables, one linear constraint |
| 13.3 | Rearrangement | `rearrangement_ordering_13_3` | `max_pairing`, `min_pairing` | finite domain (pairings of two triples); carrier ℤ; closed by `decide +kernel` |
| 13.4 | Monotonic bounds | `monotonic_bound_13_4` | `linear_endpoint_bound`, `negative_reciprocal_endpoint` | closed interval; linear closer |
| 13.5 | Equality-case tracking | `equality_case_tracking_13_5` | `fixed_sum_square_minimum` (n = 2 or 3) | fixed sum, sum of squares |
| 13.6 | Symmetric reduction | `symmetric_reduction_13_6` | `fixed_sum_product_maximum`, `uvw_pairwise_sum_maximum` | fixed sum, product maximum |
| 13.7 | Interval splitting | `interval_splitting_13_7` | `absolute_value_interval_maximum` | \|x − c\| on an interval; ties possible |
| 13.8 | Prove extremum | `prove_extremum_13_8` | `completed_square_minimum`, `completed_square_maximum`, `sos_two_variable_minimum` | expanded quadratic in 1 or 2 variables |

Coverage (every lane of the module over seeds 1-400). Every lane has at least
one clean question template, so every lane is `record`; the blocked templates
are rejected at admission (STYLE.md §6.3, template exclusion) and named in the
note. Counts of blocked draws in seeds 1-400 are in §8.

```coverage
module: algebra/inequality_strategy.py
stage | lane | tool | status | note
13.1 | positive_reciprocal_minimum | lean | record | excluded: "find where ... attains its minimum and its value" (§8 B-1)
13.1 | weighted_am_gm_minimum | lean | record | excluded: "Determine where ... is smallest ... and its value" (§8 B-1)
13.1 | ratio_pair_minimum | lean | record | excluded: "where is ... smallest and what is its value?" (§8 B-1)
13.2 | weighted_two_variable_minimum | lean | record | excluded: "Find the proportional equality value and minimum" (§8 B-1)
13.2 | three_variable_engel_minimum | lean | record | excluded: "Find the proportional equality case and minimum" (§8 B-1)
13.3 | max_pairing | lean | record | excluded: "Use ordering (not brute force) ... dot-product pairing", "Choose the pairing giving" (§8 B-1, B-3)
13.3 | min_pairing | lean | record | excluded: "Use ordering (not brute force) ... dot-product pairing", "Choose the pairing giving" (§8 B-1, B-3)
13.4 | linear_endpoint_bound | lean | record | excluded: "Find the endpoint value controlling the maximum" (§8 B-1)
13.4 | negative_reciprocal_endpoint | lean | record | excluded: "Find the endpoint controlling the maximum" (§8 B-1)
13.5 | fixed_sum_square_minimum | lean | record | excluded: "where is ... smallest and what is its value?" (§8 B-1)
13.6 | fixed_sum_product_maximum | lean | record | excluded: "where is $xy$ largest and what is its value?" (§8 B-1), "bound $xy$ from above" (§8 B-2)
13.6 | uvw_pairwise_sum_maximum | lean | record | excluded: "Use symmetric reduction to bound", "Find the sharp pairwise-product bound" (§8 B-2)
13.7 | absolute_value_interval_maximum | lean | record | excluded: "select the endpoint" (§8 B-1), "Use interval splitting to bound" (§8 B-2)
13.8 | completed_square_minimum | lean | record | excluded: "and where it occurs", "and the equality point", "state where equality holds" (§8 B-1); 2 of 5 templates clean
13.8 | completed_square_maximum | lean | record | excluded: "and where it occurs", "and the equality point", "state where equality holds" (§8 B-1); 2 of 5 templates clean
13.8 | sos_two_variable_minimum | lean | record | excluded: "and where it occurs", "and the equality point", "state where equality holds", "Write ... as a sum of squares and give" (§8 B-1); 1 of 5 templates clean
```

## 2. Tool

`lean` for all 16 lanes. Band 13 is in bands 9-30, where STYLE.md §6.1 fixes
Lean with no Python fallback. Every lane states its question's property (the
extremum as `IsLeast`/`IsGreatest`, not an arithmetic shadow) and pins its value.

Lean probe per lane (R7), v2 (G3, 2026-09-26), run on the 3070 through
`lean_check.sh` with this file's renderer (§4.3): up to 20 distinct admitted
statements per lane (the largest admitted record of seeds 1-400 by token
count, one draw of every signature template, then the first admitted draws).
Each statement was checked together with its uniqueness theorem `u`, built by
`lanes.uniqueness_theorem` from the lane block exactly as the linter builds it:
**316 of 316** `t` and **316 of 316** `u` checked, axioms `[propext,
Classical.choice, Quot.sound]` only, no error, no warning other than the
unused-variable linter. The largest probe file (13.2 three variables, 20 `t`
and 20 `u`) took 10.3 s wall on the 3070, so no single body is near the
10 s kernel budget. For 13.1 `positive_reciprocal_minimum` (11 statements) and
`weighted_am_gm_minimum` (9 statements) that is the whole instance space. The
same renderer recomputed the value from the question for every admitted draw of
seeds 1-400 and matched the DSL answer in **2,238 of 2,238** draws; the other
962 draws are the excluded templates of §8 B-1, B-2 and B-3. There is no O-3
case in this family.

## 3. Current DSL record

Verbatim from `./.venv/bin/python scripts/trace_design/sample_stage.py <id> --seeds <seeds> --payload`
at difficulty 1.0 (the pilot's seeds; seeds 1-4 draw lane 0 of each
substage, so seeds 5 and 7 are added to reach the other lanes). `cert_payload`
is `None` for every draw of this module.

### 13.1

```text
stage 13.1  generator am_gm_direct_13_1  class olympiad_data.generators.algebra.inequality_strategy.AmGmDirectGenerator

===== seed 1  tokens 195  answer '22'
For $x>0$, find the minimum of $x + 121/x$.
<|S|>
<|0|> given: x>0, f(x)=x+121/x
<|1|> goal: min f
<|2|> use: am_gm(x, 121/x): x+121/x ≥ 2√(x·121/x) = 2√121
<|3|> eval: 2√121 = 2·11 = 22
<|4|> eq_iff: x=121/x ← x²=121 → x=11 (x>0)
<|5|> check: f(11) = 11+121/11 = 11+11 = 22 ✓
<|6|> answer: 22
<|/S|>
<|A|>
22
<|/A|>
--- cert_payload: None
--- numeric_answer: 22.0  symbolic_answer: '22'

===== seed 2  tokens 164  answer '6'
For $x>0$, find the minimum of $x + 9/x$.
<|S|>
<|0|> given: x>0, f(x)=x+9/x
<|1|> goal: min f
<|2|> use: am_gm(x, 9/x): x+9/x ≥ 2√(x·9/x) = 2√9
<|3|> eval: 2√9 = 2·3 = 6
<|4|> eq_iff: x=9/x ← x²=9 → x=3 (x>0)
<|5|> check: f(3) = 3+9/3 = 3+3 = 6 ✓
<|6|> answer: 6
<|/S|>
<|A|>
6
<|/A|>
--- cert_payload: None
--- numeric_answer: 6.0  symbolic_answer: '6'

===== seed 3  tokens 196  answer '22'
Find the smallest value of $x + 121/x$ over $x>0$.
<|S|>
<|0|> given: x>0, f(x)=x+121/x
<|1|> goal: min f
<|2|> use: am_gm(x, 121/x): x+121/x ≥ 2√(x·121/x) = 2√121
<|3|> eval: 2√121 = 2·11 = 22
<|4|> eq_iff: x=121/x ← x²=121 → x=11 (x>0)
<|5|> check: f(11) = 11+121/11 = 11+11 = 22 ✓
<|6|> answer: 22
<|/S|>
<|A|>
22
<|/A|>
--- cert_payload: None
--- numeric_answer: 22.0  symbolic_answer: '22'

===== seed 5  tokens 192  answer '19'
For positive $x,y$, find the sharp lower bound of $x/y + y/x + 17$.
<|S|>
<|0|> given: x,y>0, f=x/y+y/x+17
<|1|> goal: min f
<|2|> sub: t=x/y → f = t+1/t+17, t>0
<|3|> use: am_gm(t, 1/t): t+1/t ≥ 2√(t·1/t) = 2
<|4|> eval: min f = 2+17 = 19
<|5|> eq_iff: t=1 ← t²=1, t>0 → x=y
<|6|> check: x=y: 1+1+17 = 19 ✓
<|7|> answer: 19
<|/S|>
<|A|>
19
<|/A|>
--- cert_payload: None
--- numeric_answer: 19.0  symbolic_answer: '19'

===== seed 7  tokens 218  answer '12'
For positive $x$, find the attainable AM-GM floor of $2x + 64/x^2$.
<|S|>
<|0|> given: x>0, f(x)=2x+64/x²
<|1|> goal: min f
<|2|> rw: 2x+64/x² = x+x+64/x²
<|3|> use: am_gm(x, x, 64/x²): x+x+64/x² ≥ 3∛(x·x·64/x²) = 3∛64
<|4|> eval: 3∛64 = 3·4 = 12
<|5|> eq_iff: x=64/x² ← x³=64 → x=4
<|6|> check: f(4) = 2·4+64/16 = 8+4 = 12 ✓
<|7|> answer: 12
<|/S|>
<|A|>
12
<|/A|>
--- cert_payload: None
--- numeric_answer: 12.0  symbolic_answer: '12'
```

### 13.2

```text
stage 13.2  generator cauchy_engel_13_2  class olympiad_data.generators.algebra.inequality_strategy.CauchyEngelGenerator

===== seed 1  tokens 221  answer '20'
For positive $x,y$ summing to 10, minimize $x^2/2 + y^2/3$.
<|S|>
<|0|> given: x,y>0, x+y=10, f=x²/2+y²/3
<|1|> goal: min f
<|2|> gate: 2>0, 3>0
<|3|> use: engel(x²/2, y²/3): x²/2+y²/3 ≥ (x+y)²/(2+3)
<|4|> eval: 10²/5 = 100/5 = 20
<|5|> eq_iff: x/2=y/3 ← x=4, y=6: 4/2 = 6/3 ✓
<|6|> check: f(4,6) = 16/2+36/3 = 8+12 = 20 ✓
<|7|> answer: 20
<|/S|>
<|A|>
20
<|/A|>
--- cert_payload: None
--- numeric_answer: 20.0  symbolic_answer: '20'

===== seed 2  tokens 218  answer '48'
Apply the Engel form to minimize $x^2/2 + y^2/1$ when $x+y=12$.
<|S|>
<|0|> given: x,y>0, x+y=12, f=x²/2+y²/1
<|1|> goal: min f
<|2|> gate: 2>0, 1>0
<|3|> use: engel(x²/2, y²/1): x²/2+y²/1 ≥ (x+y)²/(2+1)
<|4|> eval: 12²/3 = 144/3 = 48
<|5|> eq_iff: x/2=y/1 ← x=8, y=4: 8/2 = 4 ✓
<|6|> check: f(8,4) = 64/2+16 = 32+16 = 48 ✓
<|7|> answer: 48
<|/S|>
<|A|>
48
<|/A|>
--- cert_payload: None
--- numeric_answer: 48.0  symbolic_answer: '48'

===== seed 3  tokens 242  answer '396'
For positive $x,y$ summing to 66, minimize $x^2/3 + y^2/8$.
<|S|>
<|0|> given: x,y>0, x+y=66, f=x²/3+y²/8
<|1|> goal: min f
<|2|> gate: 3>0, 8>0
<|3|> use: engel(x²/3, y²/8): x²/3+y²/8 ≥ (x+y)²/(3+8)
<|4|> eval: 66²/11 = 4,356/11 = 396
<|5|> eq_iff: x/3=y/8 ← x=18, y=48: 18/3 = 48/8 ✓
<|6|> check: f(18,48) = 324/3+2,304/8 = 108+288 = 396 ✓
<|7|> answer: 396
<|/S|>
<|A|>
396
<|/A|>
--- cert_payload: None
--- numeric_answer: 396.0  symbolic_answer: '396'

===== seed 5  tokens 298  answer '250'
Apply the 3-variable Engel form to minimize $x^2/6 + y^2/3 + z^2/1$ under $x+y+z=50$.
<|S|>
<|0|> given: x,y,z>0, x+y+z=50, f=x²/6+y²/3+z²/1
<|1|> goal: min f
<|2|> gate: 6>0, 3>0, 1>0
<|3|> use: engel(x²/6, y²/3, z²/1): x²/6+y²/3+z²/1 ≥ (x+y+z)²/(6+3+1)
<|4|> eval: 50²/10 = 2,500/10 = 250
<|5|> eq_iff: x/6=y/3=z/1 ← x=30, y=15, z=5: 30/6 = 15/3 = 5 ✓
<|6|> check: f(30,15,5) = 900/6+225/3+25 = 150+75+25 = 250 ✓
<|7|> answer: 250
<|/S|>
<|A|>
250
<|/A|>
--- cert_payload: None
--- numeric_answer: 250.0  symbolic_answer: '250'
```

### 13.3

```text
stage 13.3  generator rearrangement_ordering_13_3  class olympiad_data.generators.algebra.inequality_strategy.RearrangementOrderingGenerator

===== seed 1  tokens 189  answer '91'
For ordered triples $(−7,−1,9)$ and $(−6,5,6)$, find the maximum paired-product sum.
<|S|>
<|0|> given: (−7,−1,9) ↑, (−6,5,6) ↑
<|1|> goal: max Σ paired products
<|2|> use: rearrangement: same-order pairing → max
<|3|> eval: −7·−6 = 42, −1·5 = −5, 9·6 = 54
<|4|> eval: 42+−5+54 = 91
<|5|> check: swap −7↔−1 partners: −7·5+−1·−6+9·6 = −35+6+54 = 25 ≤ 91 ✓
<|6|> answer: 91
<|/S|>
<|A|>
91
<|/A|>
--- cert_payload: None
--- numeric_answer: 91.0  symbolic_answer: '91'

===== seed 2  tokens 193  answer '31'
After confirming both triples are sorted, find the maximum paired-product value of $(−7,−4,2)$ and $(−1,0,12)$.
<|S|>
<|0|> given: (−7,−4,2) ↑, (−1,0,12) ↑
<|1|> goal: max Σ paired products
<|2|> use: rearrangement: same-order pairing → max
<|3|> eval: −7·−1 = 7, −4·0 = 0, 2·12 = 24
<|4|> eval: 7+0+24 = 31
<|5|> check: swap −7↔−4 partners: −7·0+−4·−1+2·12 = 0+4+24 = 28 ≤ 31 ✓
<|6|> answer: 31
<|/S|>
<|A|>
31
<|/A|>
--- cert_payload: None
--- numeric_answer: 31.0  symbolic_answer: '31'

===== seed 3  tokens 195  answer '128'
After confirming both triples are sorted, find the maximum paired-product value of $(−5,8,9)$ and $(2,6,10)$.
<|S|>
<|0|> given: (−5,8,9) ↑, (2,6,10) ↑
<|1|> goal: max Σ paired products
<|2|> use: rearrangement: same-order pairing → max
<|3|> eval: −5·2 = −10, 8·6 = 48, 9·10 = 90
<|4|> eval: −10+48+90 = 128
<|5|> check: swap −5↔8 partners: −5·6+8·2+9·10 = −30+16+90 = 76 ≤ 128 ✓
<|6|> answer: 128
<|/S|>
<|A|>
128
<|/A|>
--- cert_payload: None
--- numeric_answer: 128.0  symbolic_answer: '128'

===== seed 5  tokens 201  answer '-103'
Given sorted triples $(2,7,11)$ and $(−9,−2,5)$, find the minimum possible sum of paired products.
<|S|>
<|0|> given: (2,7,11) ↑, (−9,−2,5) ↑
<|1|> goal: min Σ paired products
<|2|> use: rearrangement: opposite-order pairing → min
<|3|> eval: 2·5 = 10, 7·−2 = −14, 11·−9 = −99
<|4|> eval: 10+−14+−99 = −103
<|5|> check: swap 2↔7 partners: 2·−2+7·5+11·−9 = −4+35+−99 = −68 ≥ −103 ✓
<|6|> answer: −103
<|/S|>
<|A|>
-103
<|/A|>
--- cert_payload: None
--- numeric_answer: -103.0  symbolic_answer: '-103'
```

### 13.4

```text
stage 13.4  generator monotonic_bound_13_4  class olympiad_data.generators.algebra.inequality_strategy.MonotonicBoundGenerator

===== seed 1  tokens 164  answer '-32'
After checking the slope sign, maximize $7x+24$ on $[-20,-8]$.
<|S|>
<|0|> given: −20≤x≤−8, f(x)=7x+24
<|1|> goal: max f
<|2|> use: monotonicity: slope 7>0 → f increasing → max at x=−8
<|3|> eval: f(−8) = 7·−8+24 = −56+24 = −32
<|4|> check: f(−20) = 7·−20+24 = −140+24 = −116 < −32 ✓
<|5|> answer: −32
<|/S|>
<|A|>
-32
<|/A|>
--- cert_payload: None
--- numeric_answer: -32.0  symbolic_answer: '-32'

===== seed 2  tokens 176  answer '121'
Find the endpoint value controlling the maximum of $-10x-19$ for $-14 <= x <= -1$.
<|S|>
<|0|> given: −14≤x≤−1, f(x)=−10x−19
<|1|> goal: max f
<|2|> use: monotonicity: slope −10<0 → f decreasing → max at x=−14
<|3|> eval: f(−14) = −10·−14−19 = 140−19 = 121
<|4|> check: f(−1) = −10·−1−19 = 10−19 = −9 < 121 ✓
<|5|> answer: 121
<|/S|>
<|A|>
121
<|/A|>
--- cert_payload: None
--- numeric_answer: 121.0  symbolic_answer: '121'

===== seed 3  tokens 159  answer '3'
For the closed interval $[-16,-1]$, compute the attained maximum of $7x+10$.
<|S|>
<|0|> given: −16≤x≤−1, f(x)=7x+10
<|1|> goal: max f
<|2|> use: monotonicity: slope 7>0 → f increasing → max at x=−1
<|3|> eval: f(−1) = 7·−1+10 = −7+10 = 3
<|4|> check: f(−16) = 7·−16+10 = −112+10 = −102 < 3 ✓
<|5|> answer: 3
<|/S|>
<|A|>
3
<|/A|>
--- cert_payload: None
--- numeric_answer: 3.0  symbolic_answer: '3'

===== seed 5  tokens 163  answer '-1/13'
For the negative interval $[-13,-2]$, find the attained maximum of $1/x$.
<|S|>
<|0|> given: −13≤x≤−2, f(x)=1/x
<|1|> goal: max f
<|2|> gate: 0∉[−13,−2] ✓
<|3|> use: monotonicity: x<0 → 1/x decreasing → max at x=−13
<|4|> eval: f(−13) = 1/−13 = −1/13
<|5|> check: −1/13 > f(−2) = −1/2 ✓
<|6|> answer: −1/13
<|/S|>
<|A|>
-1/13
<|/A|>
--- cert_payload: None
--- numeric_answer: -0.07692307692307693  symbolic_answer: '-1/13'
```

### 13.5

```text
stage 13.5  generator equality_case_tracking_13_5  class olympiad_data.generators.algebra.inequality_strategy.EqualityCaseTrackingGenerator

===== seed 1  tokens 182  answer '289/2'
Given real $x+y=17$, find the minimum of $x^2+y^2$.
<|S|>
<|0|> given: x,y∈R, x+y=17
<|1|> goal: min x²+y²
<|2|> use: qm_am(x,y): x²+y² ≥ (x+y)²/2
<|3|> eval: 17²/2 = 289/2 = 289/2
<|4|> eq_iff: x=y ← x=y=17/2=17/2
<|5|> check: 2·(17/2)² = 2·289/4 = 289/2 ✓
<|6|> answer: 289/2
<|/S|>
<|A|>
289/2
<|/A|>
--- cert_payload: None
--- numeric_answer: 144.5  symbolic_answer: '289/2'

===== seed 2  tokens 186  answer '225/2'
Given real $x+y=-15$, find the minimum of $x^2+y^2$.
<|S|>
<|0|> given: x,y∈R, x+y=−15
<|1|> goal: min x²+y²
<|2|> use: qm_am(x,y): x²+y² ≥ (x+y)²/2
<|3|> eval: −15²/2 = 225/2 = 225/2
<|4|> eq_iff: x=y ← x=y=−15/2=−15/2
<|5|> check: 2·(−15/2)² = 2·225/4 = 225/2 ✓
<|6|> answer: 225/2
<|/S|>
<|A|>
225/2
<|/A|>
--- cert_payload: None
--- numeric_answer: 112.5  symbolic_answer: '225/2'

===== seed 3  tokens 169  answer '162'
For $x+y=18$, where is $x^2+y^2$ smallest and what is its value?
<|S|>
<|0|> given: x,y∈R, x+y=18
<|1|> goal: min x²+y²
<|2|> use: qm_am(x,y): x²+y² ≥ (x+y)²/2
<|3|> eval: 18²/2 = 324/2 = 162
<|4|> eq_iff: x=y ← x=y=18/2=9
<|5|> check: 9²+9² = 81+81 = 162 ✓
<|6|> answer: 162
<|/S|>
<|A|>
162
<|/A|>
--- cert_payload: None
--- numeric_answer: 162.0  symbolic_answer: '162'

===== seed 5  tokens 182  answer '3'
For $x+y+z=3$, where is $x^2+y^2+z^2$ smallest and what is its value?
<|S|>
<|0|> given: x,y,z∈R, x+y+z=3
<|1|> goal: min x²+y²+z²
<|2|> use: qm_am(x,y,z): x²+y²+z² ≥ (x+y+z)²/3
<|3|> eval: 3²/3 = 9/3 = 3
<|4|> eq_iff: x=y=z ← x=y=z=3/3=1
<|5|> check: 1²+1²+1² = 1+1+1 = 3 ✓
<|6|> answer: 3
<|/S|>
<|A|>
3
<|/A|>
--- cert_payload: None
--- numeric_answer: 3.0  symbolic_answer: '3'
```

### 13.6

```text
stage 13.6  generator symmetric_reduction_13_6  class olympiad_data.generators.algebra.inequality_strategy.SymmetricReductionInequalityGenerator

===== seed 1  tokens 249  answer '289/4'
For real $x,y$ with $x+y=17$, find the maximum of $xy$.
<|S|>
<|0|> given: x,y∈R, x+y=17
<|1|> goal: max xy
<|2|> rw: (x+y)²−(x−y)² = 4xy
<|3|> use: sq_nonneg(x−y): (x−y)² ≥ 0 → 4xy ≤ (x+y)² → xy ≤ (x+y)²/4
<|4|> eval: 17²/4 = 289/4 = 289/4
<|5|> eq_iff: x=y ← x=y=17/2=17/2
<|6|> check: 17/2·17/2 = 289/4; (17/2−1)·(17/2+1) = 289/4−1 = 285/4 < 289/4 ✓
<|7|> answer: 289/4
<|/S|>
<|A|>
289/4
<|/A|>
--- cert_payload: None
--- numeric_answer: 72.25  symbolic_answer: '289/4'

===== seed 2  tokens 255  answer '225/4'
For real $x,y$ with $x+y=-15$, find the maximum of $xy$.
<|S|>
<|0|> given: x,y∈R, x+y=−15
<|1|> goal: max xy
<|2|> rw: (x+y)²−(x−y)² = 4xy
<|3|> use: sq_nonneg(x−y): (x−y)² ≥ 0 → 4xy ≤ (x+y)² → xy ≤ (x+y)²/4
<|4|> eval: −15²/4 = 225/4 = 225/4
<|5|> eq_iff: x=y ← x=y=−15/2=−15/2
<|6|> check: −15/2·−15/2 = 225/4; (−15/2−1)·(−15/2+1) = 225/4−1 = 221/4 < 225/4 ✓
<|7|> answer: 225/4
<|/S|>
<|A|>
225/4
<|/A|>
--- cert_payload: None
--- numeric_answer: 56.25  symbolic_answer: '225/4'

===== seed 3  tokens 210  answer '81'
Use the squared-gap identity to maximize $xy$ at $x+y=18$.
<|S|>
<|0|> given: x,y∈R, x+y=18
<|1|> goal: max xy
<|2|> rw: (x+y)²−(x−y)² = 4xy
<|3|> use: sq_nonneg(x−y): (x−y)² ≥ 0 → 4xy ≤ (x+y)² → xy ≤ (x+y)²/4
<|4|> eval: 18²/4 = 324/4 = 81
<|5|> eq_iff: x=y ← x=y=18/2=9
<|6|> check: 9·9 = 81; (9−1)·(9+1) = 81−1 = 80 < 81 ✓
<|7|> answer: 81
<|/S|>
<|A|>
81
<|/A|>
--- cert_payload: None
--- numeric_answer: 81.0  symbolic_answer: '81'

===== seed 5  tokens 273  answer '48'
Find the equal-variable maximum of $xy+yz+zx$ at $x+y+z=12$, $x,y,z\ge 0$.
<|S|>
<|0|> given: x,y,z≥0, x+y+z=12
<|1|> goal: max xy+yz+zx
<|2|> rw: (x+y+z)² = x²+y²+z²+2(xy+yz+zx)
<|3|> use: sos(x,y,z): x²+y²+z² ≥ xy+yz+zx
<|4|> rw: 12² = 144 ≥ 3(xy+yz+zx) → xy+yz+zx ≤ 144/3 = 48
<|5|> eq_iff: x=y=z ← x=y=z=12/3=4
<|6|> check: 3·(4)² = 48; (4−1,4,4+1) → xy+yz+zx = 48−1 = 47 < 48 ✓
<|7|> answer: 48
<|/S|>
<|A|>
48
<|/A|>
--- cert_payload: None
--- numeric_answer: 48.0  symbolic_answer: '48'
```

### 13.7

```text
stage 13.7  generator interval_splitting_13_7  class olympiad_data.generators.algebra.inequality_strategy.IntervalSplittingGenerator

===== seed 1  tokens 214  answer '19'
Compare endpoint distances from the corner to maximize $|x+16|$ on $[-35,-13]$.
<|S|>
<|0|> given: −35≤x≤−13, f(x)=|x+16|
<|1|> goal: max f
<|2|> route: interval_split at corner x=−16
<|3|> case: x≤−16 → f=−16−x, max at x=−35: −16−(−35) = 19
<|4|> case: x≥−16 → f=x+16, max at x=−13: (−13)+16 = 3
<|5|> eval: max(19,3) = 19
<|6|> check: |−35−−16| = 19 ≥ |−13−−16| = 3 ✓
<|7|> answer: 19
<|/S|>
<|A|>
19
<|/A|>
--- cert_payload: None
--- numeric_answer: 19.0  symbolic_answer: '19'

===== seed 2  tokens 209  answer '3'
Use interval splitting to bound $|x+21|$ for $-24 \leq x ≤ -18$.
<|S|>
<|0|> given: −24≤x≤−18, f(x)=|x+21|
<|1|> goal: max f
<|2|> route: interval_split at corner x=−21
<|3|> case: x≤−21 → f=−21−x, max at x=−24: −21−(−24) = 3
<|4|> case: x≥−21 → f=x+21, max at x=−18: (−18)+21 = 3
<|5|> eval: max(3,3) = 3
<|6|> check: |−24−−21| = 3 ≥ |−18−−21| = 3 ✓
<|7|> answer: 3
<|/S|>
<|A|>
3
<|/A|>
--- cert_payload: None
--- numeric_answer: 3.0  symbolic_answer: '3'

===== seed 3  tokens 197  answer '19'
Check both pieces of $|x+9|$ and select the endpoint on $[-28,9]$.
<|S|>
<|0|> given: −28≤x≤9, f(x)=|x+9|
<|1|> goal: max f
<|2|> route: interval_split at corner x=−9
<|3|> case: x≤−9 → f=−9−x, max at x=−28: −9−(−28) = 19
<|4|> case: x≥−9 → f=x+9, max at x=9: (9)+9 = 18
<|5|> eval: max(19,18) = 19
<|6|> check: |−28−−9| = 19 ≥ |9−−9| = 18 ✓
<|7|> answer: 19
<|/S|>
<|A|>
19
<|/A|>
--- cert_payload: None
--- numeric_answer: 19.0  symbolic_answer: '19'
```

### 13.8

```text
stage 13.8  generator prove_extremum_13_8  class olympiad_data.generators.algebra.inequality_strategy.ProveExtremumGenerator

===== seed 1  tokens 171  answer '12'
Find the minimum of $x^2-14x+61$ and where it occurs.
<|S|>
<|0|> given: f(x)=x²−14x+61
<|1|> goal: min f
<|2|> rw: x²−14x+61 = (x−7)²−49+61 = (x−7)²+12
<|3|> use: sq_nonneg(x−7): (x−7)² ≥ 0 → f ≥ 12
<|4|> eq_iff: x=7 ← (x−7)²=0
<|5|> check: f(7) = 49−98+61 = 12 ✓
<|6|> answer: 12
<|/S|>
<|A|>
12
<|/A|>
--- cert_payload: None
--- numeric_answer: 12.0  symbolic_answer: '12'

===== seed 2  tokens 186  answer '-10'
Find the sharp lower bound of $x^2+20x+90$ and the equality point.
<|S|>
<|0|> given: f(x)=x²+20x+90
<|1|> goal: min f
<|2|> rw: x²+20x+90 = (x+10)²−100+90 = (x+10)²−10
<|3|> use: sq_nonneg(x+10): (x+10)² ≥ 0 → f ≥ −10
<|4|> eq_iff: x=−10 ← (x+10)²=0
<|5|> check: f(−10) = 100−200+90 = −10 ✓
<|6|> answer: −10
<|/S|>
<|A|>
-10
<|/A|>
--- cert_payload: None
--- numeric_answer: -10.0  symbolic_answer: '-10'

===== seed 3  tokens 165  answer '5'
Complete the square to find the minimum of $x^2-14x+54$.
<|S|>
<|0|> given: f(x)=x²−14x+54
<|1|> goal: min f
<|2|> rw: x²−14x+54 = (x−7)²−49+54 = (x−7)²+5
<|3|> use: sq_nonneg(x−7): (x−7)² ≥ 0 → f ≥ 5
<|4|> eq_iff: x=7 ← (x−7)²=0
<|5|> check: f(7) = 49−98+54 = 5 ✓
<|6|> answer: 5
<|/S|>
<|A|>
5
<|/A|>
--- cert_payload: None
--- numeric_answer: 5.0  symbolic_answer: '5'

===== seed 5  tokens 220  answer '-1'
Complete the square in $x$ and $y$ to find the minimum of $x^2+8x+y^2-24y+159$.
<|S|>
<|0|> given: f=x²+8x+y²−24y+159
<|1|> goal: min f
<|2|> rw: f = (x+4)²−16+(y−12)²−144+159 = (x+4)²+(y−12)²−1
<|3|> use: sq_nonneg: (x+4)²≥0, (y−12)²≥0 → f ≥ −1
<|4|> eq_iff: x=−4, y=12 ← both squares =0
<|5|> check: f(−4,12) = 16−32+144−288+159 = −1 ✓
<|6|> answer: −1
<|/S|>
<|A|>
-1
<|/A|>
--- cert_payload: None
--- numeric_answer: -1.0  symbolic_answer: '-1'

===== seed 7  tokens 173  answer '0'
Find the maximum of $-x^2-16x-64$ and where it occurs.
<|S|>
<|0|> given: f(x)=−x²−16x−64
<|1|> goal: max f
<|2|> rw: −x²−16x−64 = −(x+8)²+64−64 = −(x+8)²
<|3|> use: sq_nonneg(x+8): −(x+8)² ≤ 0 → f ≤ 0
<|4|> eq_iff: x=−8 ← (x+8)²=0
<|5|> check: f(−8) = −64+128−64 = 0 ✓
<|6|> answer: 0
<|/S|>
<|A|>
0
<|/A|>
--- cert_payload: None
--- numeric_answer: 0.0  symbolic_answer: '0'
```

## 4. Instance and IR

The generator emits no IR and no `cert_payload`. Every value below is a local
variable inside `generate()` that goes into f-strings and nowhere else.

### 4.1 Facts and relations (`olympiad.ir.2`)

`w` is the witness, the equality point. The Lean proof writes it, so the IR has
to carry it. It is not an answer and not a hole.

| lane | facts (from the question) | relations | `answer_type` / comparator `type` | witness |
|---|---|---|---|---|
| 13.1 positive_reciprocal | `k` | `m := sym:isqrt(k)`; `value := 2 × m` | int / `int` | `x := m` |
| 13.1 weighted | `k` | `m := sym:icbrt(k)`; `value := 3 × m` | int / `int` | `x := m` |
| 13.1 ratio | `c` | `value := c + 2` | int / `int` | `x := 1, y := 1` (C-B6) |
| 13.2 (n = 2, 3) | `a_i`, `total`, `positive` (whether the question states positivity) | `S := Σ a_i`; `value := total² ÷ S` | int / `int` | `x_i := total × a_i ÷ S` |
| 13.3 max / min | `a`, `b` (sorted triples) | `value := a0×b0 + a1×b1 + a2×b2` (max) or `a0×b2 + a1×b1 + a2×b0` (min) | int / `int` | `σ := 1` or `σ := Equiv.swap 0 2` |
| 13.4 linear | `m, b, l, r` | `value := max(m×l + b, m×r + b)` | int / `int` | `x := r if m > 0 else l` (a `pred` relation) |
| 13.4 reciprocal | `l, r` (r < 0) | `value := 1 ÷ l` | rational / `rational` | `x := l` |
| 13.5 | `n`, `total` | `value := total² ÷ n` | rational / `rational` | `x_i := total ÷ n` |
| 13.6 product | `total` | `value := total² ÷ 4` | rational / `rational` | `x, y := total ÷ 2` |
| 13.6 uvw | `total` | `value := total² ÷ 3` | rational / `rational` | `x, y, z := total ÷ 3` |
| 13.7 | `c, l, r` | `value := max(c − l, r − c)` | int / `int` | `x := l if c − l ≥ r − c else r` (a tie goes to the left end) |
| 13.8 min / max | `b, c` of `x² + bx + c` (min) or `−x² + bx + c` (max) | min: `h := −b ÷ 2`, `value := c − h²`; max: `h := b ÷ 2`, `value := c + h²` | int / `int` | `x := h` |
| 13.8 sos | `bx, by, c0` | `p := −bx ÷ 2`; `q := −by ÷ 2`; `value := c0 − p² − q²` | int / `int` | `x := p, y := q` |

Two gaps in the IR grammar (Spec 02 §6.3):

- 13.1 needs an integer square root and an integer cube root, which the `arith`
  grammar does not have. The generator draws `m` first and derives `k = m²` or
  `k = m³`, so the natural fix is to record `m` as a fact at draw time.
- Each witness is an argmax or argmin, not a relation value. The IR needs a slot
  for the equality point next to `answer`. For 13.4 linear and 13.7 it is a
  choice between two endpoints (a `pred`).

### 4.2 Where the values live today

| lane | lines in `inequality_strategy.py` |
|---|---|
| 13.1 weighted / ratio / reciprocal | 138-141 / 166-167 / 191-193 |
| 13.2 three-variable / two-variable | 244-248 / 280-284 |
| 13.3 | 332-351 (`a`, `b`, `partners`, `value`) |
| 13.4 reciprocal / linear | 402-403 / 430-436 (`endpoint` at 433) |
| 13.5 | 482-486 |
| 13.6 uvw / product | 542-545 / 569-572 |
| 13.7 | 612-618 (`endpoint` at 618) |
| 13.8 sos / max / min | 680-683 / 709-712 / 738 |

### 4.3 Migration note

For each lane the generator exposes `(lane, template id, facts, value,
witness)`. The template id is needed twice: admission rejects the blocked
templates (§8 B-1, B-2), and 13.2 states positivity only when its template does
(§6). The Lean body is then a pure function of the question's numbers: the
scratch renderer that produced every body in §5 reads only the question string
and recomputes the value, and it matched the DSL answer on 2,238/2,238 admitted
draws of seeds 1-400 (§2). The expression in the statement is built from the same numbers that
build the question (`x ^ 2 - 14 * x + 61`), never parsed back out of it.

The proof text is fixed per lane up to instance numbers (STYLE.md §5.5): the
witness literals, the hint centres and the 13.2 weights in the hint are the
only slots, and all of them repeat values of the instance.

## 5. Tool records

### 5.1 Statement template and canonical proof per lane

The statement, with its one hole `?v`:

```text
IsLeast    {v : T | ∃ vars : T, c1 ∧ … ∧ cn ∧ v = f} ?v     (minimum)
IsGreatest {v : T | ∃ vars : T, c1 ∧ … ∧ cn ∧ v = f} ?v     (maximum)
```

The proof has three steps; only the last one, the closer, changes by lane:

```text
  refine ⟨⟨w1, …, wk, by norm_num⟩, ?_⟩          (attained: the witness)
  rintro v ⟨vars, h1, …, hn, rfl⟩                 (bound: any point of the set)
  <have lines, then the closer>
```

| lane | `T` | conditions `c1 … cn` | `have` lines | closer |
|---|---|---|---|---|
| 13.1 reciprocal | ℝ | `0 < x` | none; the line `field_simp` clears the denominator | `nlinarith [sq_nonneg (x - m)]` |
| 13.1 weighted | ℝ | `0 < x` | none; `field_simp` | `nlinarith [sq_nonneg (x - m)]` |
| 13.1 ratio | ℝ | `0 < x`, `0 < y` | none; `field_simp` | `nlinarith [sq_nonneg (x - y)]` |
| 13.2 | ℝ | `0 < x`, `0 < y`[, `0 < z`] only when the question says positive; then `x + y [+ z] = total` | none | two variables `x ^ 2 / a + y ^ 2 / b`: `nlinarith [sq_nonneg (b * x - a * y)]`; three: `nlinarith [sq_nonneg (x - w_x), sq_nonneg (y - w_y), sq_nonneg (z - w_z)]` |
| 13.3 | ℤ | none; the set ranges over `σ : Equiv.Perm (Fin 3)` and `f` is `∑ i, ![a0, a1, a2] i * ![b0, b1, b2] (σ i)` | none | `revert σ` then `decide +kernel` |
| 13.4 linear | ℝ | `l ≤ x`, `x ≤ r` | none | `linarith` |
| 13.4 reciprocal | ℝ | `l ≤ x`, `x ≤ r` | none | `rw [div_le_iff_of_neg (by linarith)]` then `linarith` |
| 13.5 | ℝ | `x + y [+ z] = total` | none | `nlinarith [sq_nonneg (x - y)]`; three variables `nlinarith [sq_nonneg (x - y), sq_nonneg (y - z), sq_nonneg (z - x)]` |
| 13.6 product | ℝ | `x + y = total` | none | `nlinarith [sq_nonneg (x - y)]` |
| 13.6 uvw | ℝ | `0 ≤ x`, `0 ≤ y`, `0 ≤ z`, `x + y + z = total` | none | `nlinarith [sq_nonneg (x - y), sq_nonneg (y - z), sq_nonneg (z - x)]` |
| 13.7 | ℝ | `l ≤ x`, `x ≤ r` | none | `exact abs_le.2 ⟨by linarith, by linarith⟩` |
| 13.8 (all 3) | ℝ | none | none | `nlinarith [sq_nonneg (x - h)[, sq_nonneg (y - q)]]` |

In 13.3 the witness step is `refine ⟨⟨1, by decide +kernel⟩, ?_⟩` (maximum) or
`refine ⟨⟨Equiv.swap 0 2, by decide +kernel⟩, ?_⟩` (minimum), and the second
line is `rintro v ⟨σ, rfl⟩`.

The hint lists are a per-lane table (STYLE.md §5.5, REVIEW-1 M-8): each lane
block's `hints:` lines are the only hint lists its records may use. A
one-variable lane centres its square at the witness, sign-normalized
(`sq_nonneg (x + 4)` for the witness −4). The symmetric lanes (13.5, 13.6)
use the differences of the variables, `sq_nonneg (x - y)` (and the three
cyclic differences for three variables), which is the sum-of-squares identity
the substage is about and has no instance number in it. The 13.2
two-variable lane uses the Cauchy-Engel remainder `sq_nonneg (b * x - a * y)`
for `x ^ 2 / a + y ^ 2 / b`; the three-variable lane keeps the centred squares
(its cross terms are longer).

**Shorter proofs (W2A, v2.1 wave 2).** DIVERSITY-1 H5 found 4 lemma names in
this family. W2A kept a proof change only when it was shorter and
kernel-checked on every distinct admitted statement of seeds 1-400 (343
statements over 7 lanes, 0 failures, 3.7-5.3 s wall per file of up to 40
statements on the 3070). Kept: `field_simp` in place of the cancel `have`
lines in the three 13.1 lanes (largest record −20, −35, −43 tokens);
difference hints in 13.5 and 13.6 (−15, −19, −15); the Engel remainder in
13.2 two variables (−8).

Named Mathlib inequalities are longer here, so no lane uses them. W2A did not
kernel-check these forms; it counted the tokens of the one line that
instantiates the lemma, which is only the start of such a proof. AM-GM,
`Real.geom_mean_le_arith_mean2_weighted` at weights `1 / 2` for
`x + 121 / x`: 89 tokens for the `have` line, against 22 for the whole kept
tail (`field_simp` and the `nlinarith` line), and the `rpow` terms still need
rewriting lines. Cauchy-Schwarz in Engel form,
`Finset.sq_sum_div_le_sum_sq_div` over `Fin 2`: 74 tokens for the `have`
line, against 20 for the kept closer, and the `Finset` sums still need a
`simp` line. `gcongr` and `calc` need the intermediate expression written out,
which the one-line closer does not. The proof of every other lane is already
one closer line (13.3 `decide +kernel`, 13.4 `linarith`, 13.7 `abs_le.2`,
13.8 `nlinarith` with one square per variable).

**Uniqueness (STYLE.md §5.4).** The hole sits in pinning position 2
(`IsLeast`/`IsGreatest`), so every lane's proof of `u` is

```text
  intro v1 h
  exact h.unique t
```

`u` says that any value `v1` for which the statement holds equals the record's
value; it is kernel-checked beside every record (L57).

**One extremum form (STYLE.md §5.6, REVIEW-1 M-6).** Band 13 already wrote
every extremum as a set-builder of attained values with candidate variable
`v`, which is the form STYLE.md §5.6 fixes for bands 13 and 65-66. The v2
migration of this file changes no statement for M-6; L49 checks the form on
every record.

No question in this module names the function by a letter (`f(x) = …` appears
only in the DSL trace), so STYLE.md §5.2's binder-plus-defining-hypothesis form
does not apply and the expression stays inline in the set.

### 5.2 Records

Every record below is rendered by `scripts/trace_design/make_record.py` from the
live draw: the question is the sampler's, the phrase and its position come from
the seed (STYLE.md §2.1), and the guess is the DSL answer with U+2212 minus. The
body comes from this file's renderer (§4.3), which recomputes the value from the
question numbers. Every record is drawn from a clean template: the `exclude:`
predicates of each lane block drop the blocked templates (§8 B-1, B-2, B-3).

Each lane has one lane block (STYLE.md §8.4) above its records. The uniqueness
proof `u` is the same for all 16 lanes: `IsLeast.unique` or
`IsGreatest.unique` applied to the record's own theorem `t` (STYLE.md §5.4
row 2). For each lane the records include the largest admitted record of seeds
1-400 by token count (STYLE.md §9), and one record for every signature
template the lane's admitted draws use. The one control per lane is a
regression test (STYLE.md §5.4): the first record with the hole moved up by 1.

#### 13.1

`positive_reciprocal_minimum`:

Records: seeds 1, 2, 3, 72. Largest admitted record of seeds 1-400: seed 72, 148 tokens (W2A v2.1 proof; v2: 175, v1 form: 175).

```lane
stage: 13.1
lane: positive_reciprocal_minimum
tool: lean
kind: value
type: int
hole-type: ℝ
op: n[0] == 0 => amgm_reciprocal_min(m2)
op: amgm_reciprocal_min(m1)
exclude: search('find where', q)
```

```record
stage: 13.1
lane: positive_reciprocal_minimum
seed: 1
source: sampler
tool: lean
kind: value
tokens: 144
---
For $x>0$, find the minimum of $x + 121/x$.
<|tool|>lean
import Mathlib
theorem t : IsLeast {v : ℝ | ∃ x : ℝ, 0 < x ∧ v = x + 121 / x} 22 := by
  refine ⟨⟨11, by norm_num⟩, ?_⟩
  rintro v ⟨x, h1, rfl⟩
  field_simp
  nlinarith [sq_nonneg (x - 11)]
<|/tool|>
<|A|>22<|/A|><|endoftext|>
```

```record
stage: 13.1
lane: positive_reciprocal_minimum
seed: 2
source: sampler
tool: lean
kind: value
tokens: 136
---
For $x>0$, find the minimum of $x + 9/x$.
<|tool|>lean
import Mathlib
theorem t : IsLeast {v : ℝ | ∃ x : ℝ, 0 < x ∧ v = x + 9 / x} 6 := by
  refine ⟨⟨3, by norm_num⟩, ?_⟩
  rintro v ⟨x, h1, rfl⟩
  field_simp
  nlinarith [sq_nonneg (x - 3)]
<|/tool|>
<|A|>6<|/A|><|endoftext|>
```

```record
stage: 13.1
lane: positive_reciprocal_minimum
seed: 3
source: sampler
tool: lean
kind: value
tokens: 145
---
Find the smallest value of $x + 121/x$ over $x>0$.
<|tool|>lean
import Mathlib
theorem t : IsLeast {v : ℝ | ∃ x : ℝ, 0 < x ∧ v = x + 121 / x} 22 := by
  refine ⟨⟨11, by norm_num⟩, ?_⟩
  rintro v ⟨x, h1, rfl⟩
  field_simp
  nlinarith [sq_nonneg (x - 11)]
<|/tool|>
<|A|>22<|/A|><|endoftext|>
```

```record
stage: 13.1
lane: positive_reciprocal_minimum
seed: 72
source: sampler
tool: lean
kind: value
tokens: 148
---
Use a direct AM-GM bound to minimize $x + 121/x$ for positive $x$.
<|tool|>lean
import Mathlib
theorem t : IsLeast {v : ℝ | ∃ x : ℝ, 0 < x ∧ v = x + 121 / x} 22 := by
  refine ⟨⟨11, by norm_num⟩, ?_⟩
  rintro v ⟨x, h1, rfl⟩
  field_simp
  nlinarith [sq_nonneg (x - 11)]
<|/tool|>
<|A|>22<|/A|><|endoftext|>
```

```control
of: 13.1/1/sampler
wrong: 23
---
import Mathlib
theorem t : IsLeast {v : ℝ | ∃ x : ℝ, 0 < x ∧ v = x + 121 / x} 23 := by
  refine ⟨⟨11, by norm_num⟩, ?_⟩
  rintro v ⟨x, h1, rfl⟩
  field_simp
  nlinarith [sq_nonneg (x - 11)]
```

`ratio_pair_minimum`:

Records: seeds 5, 6, 53. Largest admitted record of seeds 1-400: seed 53, 167 tokens (W2A v2.1 proof; v2: 210, v1 form: 210).

```lane
stage: 13.1
lane: ratio_pair_minimum
tool: lean
kind: value
type: int
hole-type: ℝ
op: search('^For', q) => ratio_pair_min(m2)
op: ratio_pair_min(m1)
exclude: search('where is', q)
```

```record
stage: 13.1
lane: ratio_pair_minimum
seed: 5
source: sampler
tool: lean
kind: value
tokens: 165
---
For positive $x,y$, find the sharp lower bound of $x/y + y/x + 17$.
<|tool|>lean
import Mathlib
theorem t : IsLeast {v : ℝ | ∃ x y : ℝ, 0 < x ∧ 0 < y ∧ v = x / y + y / x + 17} 19 := by
  refine ⟨⟨1, 1, by norm_num⟩, ?_⟩
  rintro v ⟨x, y, h1, h2, rfl⟩
  field_simp
  nlinarith [sq_nonneg (x - y)]
<|/tool|>
<|A|>19<|/A|><|endoftext|>
```

```record
stage: 13.1
lane: ratio_pair_minimum
seed: 6
source: sampler
tool: lean
kind: value
tokens: 163
---
Minimize the scale-free expression $x/y + y/x + 6$ ($x,y>0$).
<|tool|>lean
import Mathlib
theorem t : IsLeast {v : ℝ | ∃ x y : ℝ, 0 < x ∧ 0 < y ∧ v = x / y + y / x + 6} 8 := by
  refine ⟨⟨1, 1, by norm_num⟩, ?_⟩
  rintro v ⟨x, y, h1, h2, rfl⟩
  field_simp
  nlinarith [sq_nonneg (x - y)]
<|/tool|>
<|A|>8<|/A|><|endoftext|>
```

```record
stage: 13.1
lane: ratio_pair_minimum
seed: 53
source: sampler
tool: lean
kind: value
tokens: 167
---
Minimize the scale-free expression $x/y + y/x + 14$ ($x,y>0$).
<|tool|>lean
import Mathlib
theorem t : IsLeast {v : ℝ | ∃ x y : ℝ, 0 < x ∧ 0 < y ∧ v = x / y + y / x + 14} 16 := by
  refine ⟨⟨1, 1, by norm_num⟩, ?_⟩
  rintro v ⟨x, y, h1, h2, rfl⟩
  field_simp
  nlinarith [sq_nonneg (x - y)]
<|/tool|>
<|A|>16<|/A|><|endoftext|>
```

```control
of: 13.1/5/sampler
wrong: 20
---
import Mathlib
theorem t : IsLeast {v : ℝ | ∃ x y : ℝ, 0 < x ∧ 0 < y ∧ v = x / y + y / x + 17} 20 := by
  refine ⟨⟨1, 1, by norm_num⟩, ?_⟩
  rintro v ⟨x, y, h1, h2, rfl⟩
  field_simp
  nlinarith [sq_nonneg (x - y)]
```

`weighted_am_gm_minimum`:

Records: seeds 7, 254. Largest admitted record of seeds 1-400: seed 254, 163 tokens (W2A v2.1 proof; v2: 212, v1 form: 212).

```lane
stage: 13.1
lane: weighted_am_gm_minimum
tool: lean
kind: value
type: int
hole-type: ℝ
op: search('^For', q) => amgm_weighted_min(m2)
op: amgm_weighted_min(m1)
exclude: search('Determine where', q)
```

```record
stage: 13.1
lane: weighted_am_gm_minimum
seed: 7
source: sampler
tool: lean
kind: value
tokens: 152
---
For positive $x$, find the attainable AM-GM floor of $2x + 64/x^2$.
<|tool|>lean
import Mathlib
theorem t : IsLeast {v : ℝ | ∃ x : ℝ, 0 < x ∧ v = 2 * x + 64 / x ^ 2} 12 := by
  refine ⟨⟨4, by norm_num⟩, ?_⟩
  rintro v ⟨x, h1, rfl⟩
  field_simp
  nlinarith [sq_nonneg (x - 4)]
<|/tool|>
<|A|>12<|/A|><|endoftext|>
```

```record
stage: 13.1
lane: weighted_am_gm_minimum
seed: 254
source: sampler
tool: lean
kind: value
tokens: 163
---
Minimize $2x + 1,000/x^2$ by balancing two copies of $x$ against one reciprocal-square term.
<|tool|>lean
import Mathlib
theorem t : IsLeast {v : ℝ | ∃ x : ℝ, 0 < x ∧ v = 2 * x + 1000 / x ^ 2} 30 := by
  refine ⟨⟨10, by norm_num⟩, ?_⟩
  rintro v ⟨x, h1, rfl⟩
  field_simp
  nlinarith [sq_nonneg (x - 10)]
<|/tool|>
<|A|>30<|/A|><|endoftext|>
```

```control
of: 13.1/7/sampler
wrong: 13
---
import Mathlib
theorem t : IsLeast {v : ℝ | ∃ x : ℝ, 0 < x ∧ v = 2 * x + 64 / x ^ 2} 13 := by
  refine ⟨⟨4, by norm_num⟩, ?_⟩
  rintro v ⟨x, h1, rfl⟩
  field_simp
  nlinarith [sq_nonneg (x - 4)]
```

#### 13.2

`weighted_two_variable_minimum`:

Records: seeds 1, 2, 3, 191, 59. Largest admitted record of seeds 1-400: seed 59, 192 tokens (W2A v2.1 proof; v2: 209, v1 form: 209).

```lane
stage: 13.2
lane: weighted_two_variable_minimum
tool: lean
kind: value
type: int
hole-type: ℝ
op: search('form to', q) => engel_two(n5, n2, n4)
op: search('Find the', q) => engel_two(n5, n2, n4)
op: engel_two_positive(n1, n3, n5)
exclude: search('proportional equality', q)
```

```record
stage: 13.2
lane: weighted_two_variable_minimum
seed: 1
source: sampler
tool: lean
kind: value
tokens: 183
---
For positive $x,y$ summing to 10, minimize $x^2/2 + y^2/3$.
<|tool|>lean
import Mathlib
theorem t : IsLeast {v : ℝ | ∃ x y : ℝ, 0 < x ∧ 0 < y ∧ x + y = 10 ∧ v = x ^ 2 / 2 + y ^ 2 / 3} 20 := by
  refine ⟨⟨4, 6, by norm_num⟩, ?_⟩
  rintro v ⟨x, y, h1, h2, h3, rfl⟩
  nlinarith [sq_nonneg (3 * x - 2 * y)]
<|/tool|>
<|A|>20<|/A|><|endoftext|>
```

```record
stage: 13.2
lane: weighted_two_variable_minimum
seed: 2
source: sampler
tool: lean
kind: value
tokens: 165
---
Apply the Engel form to minimize $x^2/2 + y^2/1$ when $x+y=12$.
<|tool|>lean
import Mathlib
theorem t : IsLeast {v : ℝ | ∃ x y : ℝ, x + y = 12 ∧ v = x ^ 2 / 2 + y ^ 2 / 1} 48 := by
  refine ⟨⟨8, 4, by norm_num⟩, ?_⟩
  rintro v ⟨x, y, h1, rfl⟩
  nlinarith [sq_nonneg (1 * x - 2 * y)]
<|/tool|>
<|A|>48<|/A|><|endoftext|>
```

```record
stage: 13.2
lane: weighted_two_variable_minimum
seed: 3
source: sampler
tool: lean
kind: value
tokens: 187
---
For positive $x,y$ summing to 66, minimize $x^2/3 + y^2/8$.
<|tool|>lean
import Mathlib
theorem t : IsLeast {v : ℝ | ∃ x y : ℝ, 0 < x ∧ 0 < y ∧ x + y = 66 ∧ v = x ^ 2 / 3 + y ^ 2 / 8} 396 := by
  refine ⟨⟨18, 48, by norm_num⟩, ?_⟩
  rintro v ⟨x, y, h1, h2, h3, rfl⟩
  nlinarith [sq_nonneg (8 * x - 3 * y)]
<|/tool|>
<|A|>396<|/A|><|endoftext|>
```

```record
stage: 13.2
lane: weighted_two_variable_minimum
seed: 191
source: sampler
tool: lean
kind: value
tokens: 192
---
For positive $x,y$ with $x+y=75$, find the minimum of $x^2/7 + y^2/8$.
<|tool|>lean
import Mathlib
theorem t : IsLeast {v : ℝ | ∃ x y : ℝ, 0 < x ∧ 0 < y ∧ x + y = 75 ∧ v = x ^ 2 / 7 + y ^ 2 / 8} 375 := by
  refine ⟨⟨35, 40, by norm_num⟩, ?_⟩
  rintro v ⟨x, y, h1, h2, h3, rfl⟩
  nlinarith [sq_nonneg (8 * x - 7 * y)]
<|/tool|>
<|A|>375<|/A|><|endoftext|>
```

```record
stage: 13.2
lane: weighted_two_variable_minimum
seed: 59
source: sampler
tool: lean
kind: value
tokens: 192
---
For positive $x,y$ with $x+y=40$, find the minimum of $x^2/2 + y^2/6$.
<|tool|>lean
import Mathlib
theorem t : IsLeast {v : ℝ | ∃ x y : ℝ, 0 < x ∧ 0 < y ∧ x + y = 40 ∧ v = x ^ 2 / 2 + y ^ 2 / 6} 200 := by
  refine ⟨⟨10, 30, by norm_num⟩, ?_⟩
  rintro v ⟨x, y, h1, h2, h3, rfl⟩
  nlinarith [sq_nonneg (6 * x - 2 * y)]
<|/tool|>
<|A|>200<|/A|><|endoftext|>
```

```control
of: 13.2/1/sampler
wrong: 21
---
import Mathlib
theorem t : IsLeast {v : ℝ | ∃ x y : ℝ, 0 < x ∧ 0 < y ∧ x + y = 10 ∧ v = x ^ 2 / 2 + y ^ 2 / 3} 21 := by
  refine ⟨⟨4, 6, by norm_num⟩, ?_⟩
  rintro v ⟨x, y, h1, h2, h3, rfl⟩
  nlinarith [sq_nonneg (3 * x - 2 * y)]
```

`three_variable_engel_minimum`:

Records: seeds 5, 133, 371, 12. Largest admitted record of seeds 1-400: seed 371, 247 tokens (v1 form: 256).

```lane
stage: 13.2
lane: three_variable_engel_minimum
tool: lean
kind: value
type: int
hole-type: ℝ
op: search('Find the', q) => engel_three_positive(n7, n2, n4, n6)
op: search('form to', q) => engel_three(n8, n3, n5, n7)
op: engel_three_positive(n1, n3, n5, n7)
wording: 3
exclude: search('proportional equality', q)
```

```record
stage: 13.2
lane: three_variable_engel_minimum
seed: 5
source: sampler
tool: lean
kind: value
tokens: 215
---
Apply the 3-variable Engel form to minimize $x^2/6 + y^2/3 + z^2/1$ under $x+y+z=50$.
<|tool|>lean
import Mathlib
theorem t : IsLeast {v : ℝ | ∃ x y z : ℝ, x + y + z = 50 ∧ v = x ^ 2 / 6 + y ^ 2 / 3 + z ^ 2 / 1} 250 := by
  refine ⟨⟨30, 15, 5, by norm_num⟩, ?_⟩
  rintro v ⟨x, y, z, h1, rfl⟩
  nlinarith [sq_nonneg (x - 30), sq_nonneg (y - 15), sq_nonneg (z - 5)]
<|/tool|>
<|A|>250<|/A|><|endoftext|>
```

```record
stage: 13.2
lane: three_variable_engel_minimum
seed: 133
source: sampler
tool: lean
kind: value
tokens: 243
---
Find the sharp lower bound for $x^2/3 + y^2/4 + z^2/6$ with positive variables and $x+y+z=78$.
<|tool|>lean
import Mathlib
theorem t : IsLeast {v : ℝ | ∃ x y z : ℝ, 0 < x ∧ 0 < y ∧ 0 < z ∧ x + y + z = 78 ∧ v = x ^ 2 / 3 + y ^ 2 / 4 + z ^ 2 / 6} 468 := by
  refine ⟨⟨18, 24, 36, by norm_num⟩, ?_⟩
  rintro v ⟨x, y, z, h1, h2, h3, h4, rfl⟩
  nlinarith [sq_nonneg (x - 18), sq_nonneg (y - 24), sq_nonneg (z - 36)]
<|/tool|>
<|A|>468<|/A|><|endoftext|>
```

```record
stage: 13.2
lane: three_variable_engel_minimum
seed: 371
source: sampler
tool: lean
kind: value
tokens: 247
---
For positive $x,y,z$ with $x+y+z=90$, find the minimum of $x^2/5 + y^2/4 + z^2/6$.
<|tool|>lean
import Mathlib
theorem t : IsLeast {v : ℝ | ∃ x y z : ℝ, 0 < x ∧ 0 < y ∧ 0 < z ∧ x + y + z = 90 ∧ v = x ^ 2 / 5 + y ^ 2 / 4 + z ^ 2 / 6} 540 := by
  refine ⟨⟨30, 24, 36, by norm_num⟩, ?_⟩
  rintro v ⟨x, y, z, h1, h2, h3, h4, rfl⟩
  nlinarith [sq_nonneg (x - 30), sq_nonneg (y - 24), sq_nonneg (z - 36)]
<|/tool|>
<|A|>540<|/A|><|endoftext|>
```

```record
stage: 13.2
lane: three_variable_engel_minimum
seed: 12
source: sampler
tool: lean
kind: value
tokens: 238
---
For positive $x,y,z$ summing to 42, minimize $x^2/3 + y^2/5 + z^2/6$.
<|tool|>lean
import Mathlib
theorem t : IsLeast {v : ℝ | ∃ x y z : ℝ, 0 < x ∧ 0 < y ∧ 0 < z ∧ x + y + z = 42 ∧ v = x ^ 2 / 3 + y ^ 2 / 5 + z ^ 2 / 6} 126 := by
  refine ⟨⟨9, 15, 18, by norm_num⟩, ?_⟩
  rintro v ⟨x, y, z, h1, h2, h3, h4, rfl⟩
  nlinarith [sq_nonneg (x - 9), sq_nonneg (y - 15), sq_nonneg (z - 18)]
<|/tool|>
<|A|>126<|/A|><|endoftext|>
```

```control
of: 13.2/5/sampler
wrong: 251
---
import Mathlib
theorem t : IsLeast {v : ℝ | ∃ x y z : ℝ, x + y + z = 50 ∧ v = x ^ 2 / 6 + y ^ 2 / 3 + z ^ 2 / 1} 251 := by
  refine ⟨⟨30, 15, 5, by norm_num⟩, ?_⟩
  rintro v ⟨x, y, z, h1, rfl⟩
  nlinarith [sq_nonneg (x - 30), sq_nonneg (y - 15), sq_nonneg (z - 5)]
```

#### 13.3

`max_pairing`:

Records: seeds 1, 2, 3, 180, 121. Largest admitted record of seeds 1-400: seed 180, 168 tokens (v1 form: 176).

```lane
stage: 13.3
lane: max_pairing
tool: lean
kind: value
type: int
hole-type: ℤ
op: rearrangement_max(m1, m2)
exclude: search('not brute force', q)
exclude: search('Choose the pairing', q)
```

```record
stage: 13.3
lane: max_pairing
seed: 1
source: sampler
tool: lean
kind: value
tokens: 157
---
For ordered triples $(−7,−1,9)$ and $(−6,5,6)$, find the maximum paired-product sum.
<|tool|>lean
import Mathlib
theorem t : IsGreatest {v : ℤ | ∃ σ : Equiv.Perm (Fin 3), v = ∑ i, ![-7, -1, 9] i * ![-6, 5, 6] (σ i)} 91 := by
  refine ⟨⟨1, by decide +kernel⟩, ?_⟩
  rintro v ⟨σ, rfl⟩
  revert σ
  decide +kernel
<|/tool|>
<|A|>91<|/A|><|endoftext|>
```

```record
stage: 13.3
lane: max_pairing
seed: 2
source: sampler
tool: lean
kind: value
tokens: 163
---
After confirming both triples are sorted, find the maximum paired-product value of $(−7,−4,2)$ and $(−1,0,12)$.
<|tool|>lean
import Mathlib
theorem t : IsGreatest {v : ℤ | ∃ σ : Equiv.Perm (Fin 3), v = ∑ i, ![-7, -4, 2] i * ![-1, 0, 12] (σ i)} 31 := by
  refine ⟨⟨1, by decide +kernel⟩, ?_⟩
  rintro v ⟨σ, rfl⟩
  revert σ
  decide +kernel
<|/tool|>
<|A|>31<|/A|><|endoftext|>
```

```record
stage: 13.3
lane: max_pairing
seed: 3
source: sampler
tool: lean
kind: value
tokens: 163
---
After confirming both triples are sorted, find the maximum paired-product value of $(−5,8,9)$ and $(2,6,10)$.
<|tool|>lean
import Mathlib
theorem t : IsGreatest {v : ℤ | ∃ σ : Equiv.Perm (Fin 3), v = ∑ i, ![-5, 8, 9] i * ![2, 6, 10] (σ i)} 128 := by
  refine ⟨⟨1, by decide +kernel⟩, ?_⟩
  rintro v ⟨σ, rfl⟩
  revert σ
  decide +kernel
<|/tool|>
<|A|>128<|/A|><|endoftext|>
```

```record
stage: 13.3
lane: max_pairing
seed: 180
source: sampler
tool: lean
kind: value
tokens: 168
---
After confirming both triples are sorted, find the maximum paired-product value of $(−9,−7,12)$ and $(−6,−1,10)$.
<|tool|>lean
import Mathlib
theorem t : IsGreatest {v : ℤ | ∃ σ : Equiv.Perm (Fin 3), v = ∑ i, ![-9, -7, 12] i * ![-6, -1, 10] (σ i)} 181 := by
  refine ⟨⟨1, by decide +kernel⟩, ?_⟩
  rintro v ⟨σ, rfl⟩
  revert σ
  decide +kernel
<|/tool|>
<|A|>181<|/A|><|endoftext|>
```

```record
stage: 13.3
lane: max_pairing
seed: 121
source: sampler
tool: lean
kind: value
tokens: 166
---
After confirming both triples are sorted, find the maximum paired-product value of $(−3,3,9)$ and $(−4,10,11)$.
<|tool|>lean
import Mathlib
theorem t : IsGreatest {v : ℤ | ∃ σ : Equiv.Perm (Fin 3), v = ∑ i, ![-3, 3, 9] i * ![-4, 10, 11] (σ i)} 141 := by
  refine ⟨⟨1, by decide +kernel⟩, ?_⟩
  rintro v ⟨σ, rfl⟩
  revert σ
  decide +kernel
<|/tool|>
<|A|>141<|/A|><|endoftext|>
```

```control
of: 13.3/1/sampler
wrong: 92
---
import Mathlib
theorem t : IsGreatest {v : ℤ | ∃ σ : Equiv.Perm (Fin 3), v = ∑ i, ![-7, -1, 9] i * ![-6, 5, 6] (σ i)} 92 := by
  refine ⟨⟨1, by decide +kernel⟩, ?_⟩
  rintro v ⟨σ, rfl⟩
  revert σ
  decide +kernel
```

`min_pairing`:

Records: seeds 5, 387, 280. Largest admitted record of seeds 1-400: seed 153, 174 tokens (v1 form: 182).

```lane
stage: 13.3
lane: min_pairing
tool: lean
kind: value
type: int
hole-type: ℤ
op: rearrangement_min(m1, m2)
exclude: search('not brute force', q)
exclude: search('Choose the pairing', q)
```

```record
stage: 13.3
lane: min_pairing
seed: 5
source: sampler
tool: lean
kind: value
tokens: 170
---
Given sorted triples $(2,7,11)$ and $(−9,−2,5)$, find the minimum possible sum of paired products.
<|tool|>lean
import Mathlib
theorem t : IsLeast {v : ℤ | ∃ σ : Equiv.Perm (Fin 3), v = ∑ i, ![2, 7, 11] i * ![-9, -2, 5] (σ i)} (-103) := by
  refine ⟨⟨Equiv.swap 0 2, by decide +kernel⟩, ?_⟩
  rintro v ⟨σ, rfl⟩
  revert σ
  decide +kernel
<|/tool|>
<|A|>−103<|/A|><|endoftext|>
```

```record
stage: 13.3
lane: min_pairing
seed: 387
source: sampler
tool: lean
kind: value
tokens: 170
---
After confirming both triples are sorted, find the minimum paired-product value of $(−8,−4,−3)$ and $(−3,−1,2)$.
<|tool|>lean
import Mathlib
theorem t : IsLeast {v : ℤ | ∃ σ : Equiv.Perm (Fin 3), v = ∑ i, ![-8, -4, -3] i * ![-3, -1, 2] (σ i)} (-3) := by
  refine ⟨⟨Equiv.swap 0 2, by decide +kernel⟩, ?_⟩
  rintro v ⟨σ, rfl⟩
  revert σ
  decide +kernel
<|/tool|>
<|A|>−3<|/A|><|endoftext|>
```

```record
stage: 13.3
lane: min_pairing
seed: 280
source: sampler
tool: lean
kind: value
tokens: 173
---
After confirming both triples are sorted, find the minimum paired-product value of $(−7,5,11)$ and $(−1,5,11)$.
<|tool|>lean
import Mathlib
theorem t : IsLeast {v : ℤ | ∃ σ : Equiv.Perm (Fin 3), v = ∑ i, ![-7, 5, 11] i * ![-1, 5, 11] (σ i)} (-63) := by
  refine ⟨⟨Equiv.swap 0 2, by decide +kernel⟩, ?_⟩
  rintro v ⟨σ, rfl⟩
  revert σ
  decide +kernel
<|/tool|>
<|A|>−63<|/A|><|endoftext|>
```

```record
stage: 13.3
lane: min_pairing
seed: 153
source: sampler
tool: lean
kind: value
tokens: 174
---
After confirming both triples are sorted, find the minimum paired-product value of $(−8,−7,−1)$ and $(4,9,10)$.
<|tool|>lean
import Mathlib
theorem t : IsLeast {v : ℤ | ∃ σ : Equiv.Perm (Fin 3), v = ∑ i, ![-8, -7, -1] i * ![4, 9, 10] (σ i)} (-147) := by
  refine ⟨⟨Equiv.swap 0 2, by decide +kernel⟩, ?_⟩
  rintro v ⟨σ, rfl⟩
  revert σ
  decide +kernel
<|/tool|>
<|A|>−147<|/A|><|endoftext|>
```

```control
of: 13.3/5/sampler
wrong: (-102)
---
import Mathlib
theorem t : IsLeast {v : ℤ | ∃ σ : Equiv.Perm (Fin 3), v = ∑ i, ![2, 7, 11] i * ![-9, -2, 5] (σ i)} (-102) := by
  refine ⟨⟨Equiv.swap 0 2, by decide +kernel⟩, ?_⟩
  rintro v ⟨σ, rfl⟩
  revert σ
  decide +kernel
```

#### 13.4

`linear_endpoint_bound`:

Records: seeds 1, 3, 180, 373, 8. Largest admitted record of seeds 1-400: seed 336, 150 tokens (v1 form: 157).

```lane
stage: 13.4
lane: linear_endpoint_bound
tool: lean
kind: value
type: int
hole-type: ℝ
op: search('^For', q) => linear_max(m2, n1, n2)
op: len(n) == 4 => linear_max(m1, n3, n4)
op: linear_max(m1, n2, n3)
exclude: search('endpoint value controlling', q)
```

```record
stage: 13.4
lane: linear_endpoint_bound
seed: 1
source: sampler
tool: lean
kind: value
tokens: 141
---
After checking the slope sign, maximize $7x+24$ on $[-20,-8]$.
<|tool|>lean
import Mathlib
theorem t : IsGreatest {v : ℝ | ∃ x : ℝ, -20 ≤ x ∧ x ≤ -8 ∧ v = 7 * x + 24} (-32) := by
  refine ⟨⟨-8, by norm_num⟩, ?_⟩
  rintro v ⟨x, h1, h2, rfl⟩
  linarith
<|/tool|>
<|A|>−32<|/A|><|endoftext|>
```

```record
stage: 13.4
lane: linear_endpoint_bound
seed: 3
source: sampler
tool: lean
kind: value
tokens: 138
---
For the closed interval $[-16,-1]$, compute the attained maximum of $7x+10$.
<|tool|>lean
import Mathlib
theorem t : IsGreatest {v : ℝ | ∃ x : ℝ, -16 ≤ x ∧ x ≤ -1 ∧ v = 7 * x + 10} 3 := by
  refine ⟨⟨-1, by norm_num⟩, ?_⟩
  rintro v ⟨x, h1, h2, rfl⟩
  linarith
<|/tool|>
<|A|>3<|/A|><|endoftext|>
```

```record
stage: 13.4
lane: linear_endpoint_bound
seed: 180
source: sampler
tool: lean
kind: value
tokens: 148
---
For the closed interval $[-24,15]$, compute the attained maximum of $-10x+19$.
<|tool|>lean
import Mathlib
theorem t : IsGreatest {v : ℝ | ∃ x : ℝ, -24 ≤ x ∧ x ≤ 15 ∧ v = -10 * x + 19} 259 := by
  refine ⟨⟨-24, by norm_num⟩, ?_⟩
  rintro v ⟨x, h1, h2, rfl⟩
  linarith
<|/tool|>
<|A|>259<|/A|><|endoftext|>
```

```record
stage: 13.4
lane: linear_endpoint_bound
seed: 373
source: sampler
tool: lean
kind: value
tokens: 147
---
Use monotonicity to find the maximum of $-9x+18$ on $[-17,23]$.
<|tool|>lean
import Mathlib
theorem t : IsGreatest {v : ℝ | ∃ x : ℝ, -17 ≤ x ∧ x ≤ 23 ∧ v = -9 * x + 18} 171 := by
  refine ⟨⟨-17, by norm_num⟩, ?_⟩
  rintro v ⟨x, h1, h2, rfl⟩
  linarith
<|/tool|>
<|A|>171<|/A|><|endoftext|>
```

```record
stage: 13.4
lane: linear_endpoint_bound
seed: 8
source: sampler
tool: lean
kind: value
tokens: 135
---
For $-16 <= x ≤ -12$, find the maximum of $-1x$.
<|tool|>lean
import Mathlib
theorem t : IsGreatest {v : ℝ | ∃ x : ℝ, -16 ≤ x ∧ x ≤ -12 ∧ v = -1 * x} 16 := by
  refine ⟨⟨-16, by norm_num⟩, ?_⟩
  rintro v ⟨x, h1, h2, rfl⟩
  linarith
<|/tool|>
<|A|>16<|/A|><|endoftext|>
```

```record
stage: 13.4
lane: linear_endpoint_bound
seed: 336
source: sampler
tool: lean
kind: value
tokens: 150
---
Use monotonicity to find the maximum of $12x+10$ on $[-15,-12]$.
<|tool|>lean
import Mathlib
theorem t : IsGreatest {v : ℝ | ∃ x : ℝ, -15 ≤ x ∧ x ≤ -12 ∧ v = 12 * x + 10} (-134) := by
  refine ⟨⟨-12, by norm_num⟩, ?_⟩
  rintro v ⟨x, h1, h2, rfl⟩
  linarith
<|/tool|>
<|A|>−134<|/A|><|endoftext|>
```

```control
of: 13.4/1/sampler
wrong: (-31)
---
import Mathlib
theorem t : IsGreatest {v : ℝ | ∃ x : ℝ, -20 ≤ x ∧ x ≤ -8 ∧ v = 7 * x + 24} (-31) := by
  refine ⟨⟨-8, by norm_num⟩, ?_⟩
  rintro v ⟨x, h1, h2, rfl⟩
  linarith
```

`negative_reciprocal_endpoint`:

Records: seeds 5, 17, 35. Largest admitted record of seeds 1-400: seed 63, 164 tokens (v1 form: 172).

```lane
stage: 13.4
lane: negative_reciprocal_endpoint
tool: lean
kind: value
type: rational
hole-type: ℝ
op: n[0] == 0 => reciprocal_max(m2, n3, n4)
op: n[0] == 1 => reciprocal_max(m1, n2, n3)
op: reciprocal_max(m2, n1, n2)
wording: 0
exclude: search('endpoint controlling', q)
```

```record
stage: 13.4
lane: negative_reciprocal_endpoint
seed: 5
source: sampler
tool: lean
kind: value
tokens: 160
---
For the negative interval $[-13,-2]$, find the attained maximum of $1/x$.
<|tool|>lean
import Mathlib
theorem t : IsGreatest {v : ℝ | ∃ x : ℝ, -13 ≤ x ∧ x ≤ -2 ∧ v = 1 / x} (-1 / 13) := by
  refine ⟨⟨-13, by norm_num⟩, ?_⟩
  rintro v ⟨x, h1, h2, rfl⟩
  rw [div_le_iff_of_neg (by linarith)]
  linarith
<|/tool|>
<|A|>−1/13<|/A|><|endoftext|>
```

```record
stage: 13.4
lane: negative_reciprocal_endpoint
seed: 17
source: sampler
tool: lean
kind: value
tokens: 162
---
For the negative interval $[-15,-13]$, find the attained maximum of $1/x$.
<|tool|>lean
import Mathlib
theorem t : IsGreatest {v : ℝ | ∃ x : ℝ, -15 ≤ x ∧ x ≤ -13 ∧ v = 1 / x} (-1 / 15) := by
  refine ⟨⟨-15, by norm_num⟩, ?_⟩
  rintro v ⟨x, h1, h2, rfl⟩
  rw [div_le_iff_of_neg (by linarith)]
  linarith
<|/tool|>
<|A|>−1/15<|/A|><|endoftext|>
```

```record
stage: 13.4
lane: negative_reciprocal_endpoint
seed: 35
source: sampler
tool: lean
kind: value
tokens: 163
---
After confirming $0$ is excluded, maximize $1/x$ on $[-20,-14]$.
<|tool|>lean
import Mathlib
theorem t : IsGreatest {v : ℝ | ∃ x : ℝ, -20 ≤ x ∧ x ≤ -14 ∧ v = 1 / x} (-1 / 20) := by
  refine ⟨⟨-20, by norm_num⟩, ?_⟩
  rintro v ⟨x, h1, h2, rfl⟩
  rw [div_le_iff_of_neg (by linarith)]
  linarith
<|/tool|>
<|A|>−1/20<|/A|><|endoftext|>
```

```record
stage: 13.4
lane: negative_reciprocal_endpoint
seed: 63
source: sampler
tool: lean
kind: value
tokens: 164
---
For $-15 \leq x \leq -10$, find the maximum of $1/x$.
<|tool|>lean
import Mathlib
theorem t : IsGreatest {v : ℝ | ∃ x : ℝ, -15 ≤ x ∧ x ≤ -10 ∧ v = 1 / x} (-1 / 15) := by
  refine ⟨⟨-15, by norm_num⟩, ?_⟩
  rintro v ⟨x, h1, h2, rfl⟩
  rw [div_le_iff_of_neg (by linarith)]
  linarith
<|/tool|>
<|A|>−1/15<|/A|><|endoftext|>
```

```control
of: 13.4/5/sampler
wrong: (12 / 13)
---
import Mathlib
theorem t : IsGreatest {v : ℝ | ∃ x : ℝ, -13 ≤ x ∧ x ≤ -2 ∧ v = 1 / x} (12 / 13) := by
  refine ⟨⟨-13, by norm_num⟩, ?_⟩
  rintro v ⟨x, h1, h2, rfl⟩
  rw [div_le_iff_of_neg (by linarith)]
  linarith
```

#### 13.5

`fixed_sum_square_minimum`:

Records: seeds 1, 2, 286, 7. Largest admitted record of seeds 1-400: seed 286, 213 tokens (W2A v2.1 proof; v2: 237, v1 form: 237).

```lane
stage: 13.5
lane: fixed_sum_square_minimum
tool: lean
kind: value
type: rational
hole-type: ℝ
op: search(r'\^2[^=]*=', q) => sum_squares_min_stated(m2, m1)
op: search(r'=[^$]*\$.*\^2', q) => sum_squares_min_stated(m1, m2)
op: sum_squares_min(m1)
exclude: search('where is', q)
```

```record
stage: 13.5
lane: fixed_sum_square_minimum
seed: 1
source: sampler
tool: lean
kind: value
tokens: 165
---
Given real $x+y=17$, find the minimum of $x^2+y^2$.
<|tool|>lean
import Mathlib
theorem t : IsLeast {v : ℝ | ∃ x y : ℝ, x + y = 17 ∧ v = x ^ 2 + y ^ 2} (289 / 2) := by
  refine ⟨⟨17 / 2, 17 / 2, by norm_num⟩, ?_⟩
  rintro v ⟨x, y, h1, rfl⟩
  nlinarith [sq_nonneg (x - y)]
<|/tool|>
<|A|>289/2<|/A|><|endoftext|>
```

```record
stage: 13.5
lane: fixed_sum_square_minimum
seed: 2
source: sampler
tool: lean
kind: value
tokens: 166
---
Given real $x+y=-15$, find the minimum of $x^2+y^2$.
<|tool|>lean
import Mathlib
theorem t : IsLeast {v : ℝ | ∃ x y : ℝ, x + y = -15 ∧ v = x ^ 2 + y ^ 2} (225 / 2) := by
  refine ⟨⟨-15 / 2, -15 / 2, by norm_num⟩, ?_⟩
  rintro v ⟨x, y, h1, rfl⟩
  nlinarith [sq_nonneg (x - y)]
<|/tool|>
<|A|>225/2<|/A|><|endoftext|>
```

```record
stage: 13.5
lane: fixed_sum_square_minimum
seed: 286
source: sampler
tool: lean
kind: value
tokens: 213
---
Track the equality case while proving the sharp lower bound of $x^2+y^2+z^2$ under $x+y+z=-16$.
<|tool|>lean
import Mathlib
theorem t : IsLeast {v : ℝ | ∃ x y z : ℝ, x + y + z = -16 ∧ v = x ^ 2 + y ^ 2 + z ^ 2} (256 / 3) := by
  refine ⟨⟨-16 / 3, -16 / 3, -16 / 3, by norm_num⟩, ?_⟩
  rintro v ⟨x, y, z, h1, rfl⟩
  nlinarith [sq_nonneg (x - y), sq_nonneg (y - z), sq_nonneg (z - x)]
<|/tool|>
<|A|>256/3<|/A|><|endoftext|>
```

```record
stage: 13.5
lane: fixed_sum_square_minimum
seed: 7
source: sampler
tool: lean
kind: value
tokens: 197
---
Find the attained square-sum minimum for real $x+y+z=-11$.
<|tool|>lean
import Mathlib
theorem t : IsLeast {v : ℝ | ∃ x y z : ℝ, x + y + z = -11 ∧ v = x ^ 2 + y ^ 2 + z ^ 2} (121 / 3) := by
  refine ⟨⟨-11 / 3, -11 / 3, -11 / 3, by norm_num⟩, ?_⟩
  rintro v ⟨x, y, z, h1, rfl⟩
  nlinarith [sq_nonneg (x - y), sq_nonneg (y - z), sq_nonneg (z - x)]
<|/tool|>
<|A|>121/3<|/A|><|endoftext|>
```

```control
of: 13.5/1/sampler
wrong: (291 / 2)
---
import Mathlib
theorem t : IsLeast {v : ℝ | ∃ x y : ℝ, x + y = 17 ∧ v = x ^ 2 + y ^ 2} (291 / 2) := by
  refine ⟨⟨17 / 2, 17 / 2, by norm_num⟩, ?_⟩
  rintro v ⟨x, y, h1, rfl⟩
  nlinarith [sq_nonneg (x - y)]
```

#### 13.6

`fixed_sum_product_maximum`:

Records: seeds 1, 2, 3, 258, 373. Largest admitted record of seeds 1-400: seed 2, 160 tokens (W2A v2.1 proof; v2: 189, v1 form: 189).

```lane
stage: 13.6
lane: fixed_sum_product_maximum
tool: lean
kind: value
type: rational
hole-type: ℝ
op: search('^For real', q) => product_max(m2, m3)
op: product_max(m2, m1)
exclude: search('where is', q)
exclude: search('from above', q)
```

```record
stage: 13.6
lane: fixed_sum_product_maximum
seed: 1
source: sampler
tool: lean
kind: value
tokens: 159
---
For real $x,y$ with $x+y=17$, find the maximum of $xy$.
<|tool|>lean
import Mathlib
theorem t : IsGreatest {v : ℝ | ∃ x y : ℝ, x + y = 17 ∧ v = x * y} (289 / 4) := by
  refine ⟨⟨17 / 2, 17 / 2, by norm_num⟩, ?_⟩
  rintro v ⟨x, y, h1, rfl⟩
  nlinarith [sq_nonneg (x - y)]
<|/tool|>
<|A|>289/4<|/A|><|endoftext|>
```

```record
stage: 13.6
lane: fixed_sum_product_maximum
seed: 2
source: sampler
tool: lean
kind: value
tokens: 160
---
For real $x,y$ with $x+y=-15$, find the maximum of $xy$.
<|tool|>lean
import Mathlib
theorem t : IsGreatest {v : ℝ | ∃ x y : ℝ, x + y = -15 ∧ v = x * y} (225 / 4) := by
  refine ⟨⟨-15 / 2, -15 / 2, by norm_num⟩, ?_⟩
  rintro v ⟨x, y, h1, rfl⟩
  nlinarith [sq_nonneg (x - y)]
<|/tool|>
<|A|>225/4<|/A|><|endoftext|>
```

```record
stage: 13.6
lane: fixed_sum_product_maximum
seed: 3
source: sampler
tool: lean
kind: value
tokens: 148
---
Use the squared-gap identity to maximize $xy$ at $x+y=18$.
<|tool|>lean
import Mathlib
theorem t : IsGreatest {v : ℝ | ∃ x y : ℝ, x + y = 18 ∧ v = x * y} 81 := by
  refine ⟨⟨18 / 2, 18 / 2, by norm_num⟩, ?_⟩
  rintro v ⟨x, y, h1, rfl⟩
  nlinarith [sq_nonneg (x - y)]
<|/tool|>
<|A|>81<|/A|><|endoftext|>
```

```record
stage: 13.6
lane: fixed_sum_product_maximum
seed: 258
source: sampler
tool: lean
kind: value
tokens: 157
---
Use the squared-gap identity to maximize $xy$ at $x+y=-11$.
<|tool|>lean
import Mathlib
theorem t : IsGreatest {v : ℝ | ∃ x y : ℝ, x + y = -11 ∧ v = x * y} (121 / 4) := by
  refine ⟨⟨-11 / 2, -11 / 2, by norm_num⟩, ?_⟩
  rintro v ⟨x, y, h1, rfl⟩
  nlinarith [sq_nonneg (x - y)]
<|/tool|>
<|A|>121/4<|/A|><|endoftext|>
```

```record
stage: 13.6
lane: fixed_sum_product_maximum
seed: 373
source: sampler
tool: lean
kind: value
tokens: 160
---
For real $x,y$ with $x+y=-13$, find the maximum of $xy$.
<|tool|>lean
import Mathlib
theorem t : IsGreatest {v : ℝ | ∃ x y : ℝ, x + y = -13 ∧ v = x * y} (169 / 4) := by
  refine ⟨⟨-13 / 2, -13 / 2, by norm_num⟩, ?_⟩
  rintro v ⟨x, y, h1, rfl⟩
  nlinarith [sq_nonneg (x - y)]
<|/tool|>
<|A|>169/4<|/A|><|endoftext|>
```

```control
of: 13.6/1/sampler
wrong: (293 / 4)
---
import Mathlib
theorem t : IsGreatest {v : ℝ | ∃ x y : ℝ, x + y = 17 ∧ v = x * y} (293 / 4) := by
  refine ⟨⟨17 / 2, 17 / 2, by norm_num⟩, ?_⟩
  rintro v ⟨x, y, h1, rfl⟩
  nlinarith [sq_nonneg (x - y)]
```

`uvw_pairwise_sum_maximum`:

Records: seeds 5, 40, 112. Largest admitted record of seeds 1-400: seed 40, 239 tokens (W2A v2.1 proof; v2: 263, v1 form: 263).

```lane
stage: 13.6
lane: uvw_pairwise_sum_maximum
tool: lean
kind: value
type: rational
hole-type: ℝ
op: pairwise_sum_max(n1)
exclude: search('symmetric reduction to bound', q)
exclude: search('pairwise-product bound', q)
```

```record
stage: 13.6
lane: uvw_pairwise_sum_maximum
seed: 5
source: sampler
tool: lean
kind: value
tokens: 231
---
Find the equal-variable maximum of $xy+yz+zx$ at $x+y+z=12$, $x,y,z\ge 0$.
<|tool|>lean
import Mathlib
theorem t : IsGreatest {v : ℝ | ∃ x y z : ℝ, 0 ≤ x ∧ 0 ≤ y ∧ 0 ≤ z ∧ x + y + z = 12 ∧ v = x * y + y * z + z * x} 48 := by
  refine ⟨⟨12 / 3, 12 / 3, 12 / 3, by norm_num⟩, ?_⟩
  rintro v ⟨x, y, z, h1, h2, h3, h4, rfl⟩
  nlinarith [sq_nonneg (x - y), sq_nonneg (y - z), sq_nonneg (z - x)]
<|/tool|>
<|A|>48<|/A|><|endoftext|>
```

```record
stage: 13.6
lane: uvw_pairwise_sum_maximum
seed: 40
source: sampler
tool: lean
kind: value
tokens: 239
---
Find the equal-variable maximum of $xy+yz+zx$ at $x+y+z=19$, $x,y,z\ge 0$.
<|tool|>lean
import Mathlib
theorem t : IsGreatest {v : ℝ | ∃ x y z : ℝ, 0 ≤ x ∧ 0 ≤ y ∧ 0 ≤ z ∧ x + y + z = 19 ∧ v = x * y + y * z + z * x} (361 / 3) := by
  refine ⟨⟨19 / 3, 19 / 3, 19 / 3, by norm_num⟩, ?_⟩
  rintro v ⟨x, y, z, h1, h2, h3, h4, rfl⟩
  nlinarith [sq_nonneg (x - y), sq_nonneg (y - z), sq_nonneg (z - x)]
<|/tool|>
<|A|>361/3<|/A|><|endoftext|>
```

```record
stage: 13.6
lane: uvw_pairwise_sum_maximum
seed: 112
source: sampler
tool: lean
kind: value
tokens: 239
---
Find the equal-variable maximum of $xy+yz+zx$ at $x+y+z=19$, $x,y,z\ge 0$.
<|tool|>lean
import Mathlib
theorem t : IsGreatest {v : ℝ | ∃ x y z : ℝ, 0 ≤ x ∧ 0 ≤ y ∧ 0 ≤ z ∧ x + y + z = 19 ∧ v = x * y + y * z + z * x} (361 / 3) := by
  refine ⟨⟨19 / 3, 19 / 3, 19 / 3, by norm_num⟩, ?_⟩
  rintro v ⟨x, y, z, h1, h2, h3, h4, rfl⟩
  nlinarith [sq_nonneg (x - y), sq_nonneg (y - z), sq_nonneg (z - x)]
<|/tool|>
<|A|>361/3<|/A|><|endoftext|>
```

```control
of: 13.6/5/sampler
wrong: 49
---
import Mathlib
theorem t : IsGreatest {v : ℝ | ∃ x y z : ℝ, 0 ≤ x ∧ 0 ≤ y ∧ 0 ≤ z ∧ x + y + z = 12 ∧ v = x * y + y * z + z * x} 49 := by
  refine ⟨⟨12 / 3, 12 / 3, 12 / 3, by norm_num⟩, ?_⟩
  rintro v ⟨x, y, z, h1, h2, h3, h4, rfl⟩
  nlinarith [sq_nonneg (x - y), sq_nonneg (y - z), sq_nonneg (z - x)]
```

#### 13.7

`absolute_value_interval_maximum`:

Records: seeds 1, 4, 28, 25. Largest admitted record of seeds 1-400: seed 174, 162 tokens (v1 form: 171).

```lane
stage: 13.7
lane: absolute_value_interval_maximum
tool: lean
kind: value
type: int
hole-type: ℝ
op: search('^For', q) => abs_max(m2, n1, n2)
op: len(n) == 2 => abs_max(m1, n1, n2)
op: abs_max(m1, n2, n3)
exclude: search('select the endpoint', q)
exclude: search('interval splitting to bound', q)
```

```record
stage: 13.7
lane: absolute_value_interval_maximum
seed: 1
source: sampler
tool: lean
kind: value
tokens: 160
---
Compare endpoint distances from the corner to maximize $|x+16|$ on $[-35,-13]$.
<|tool|>lean
import Mathlib
theorem t : IsGreatest {v : ℝ | ∃ x : ℝ, -35 ≤ x ∧ x ≤ -13 ∧ v = |x + 16|} 19 := by
  refine ⟨⟨-35, by norm_num⟩, ?_⟩
  rintro v ⟨x, h1, h2, rfl⟩
  exact abs_le.2 ⟨by linarith, by linarith⟩
<|/tool|>
<|A|>19<|/A|><|endoftext|>
```

```record
stage: 13.7
lane: absolute_value_interval_maximum
seed: 4
source: sampler
tool: lean
kind: value
tokens: 156
---
Compare endpoint distances from the corner to maximize $|x+9|$ on $[-19,-5]$.
<|tool|>lean
import Mathlib
theorem t : IsGreatest {v : ℝ | ∃ x : ℝ, -19 ≤ x ∧ x ≤ -5 ∧ v = |x + 9|} 10 := by
  refine ⟨⟨-19, by norm_num⟩, ?_⟩
  rintro v ⟨x, h1, h2, rfl⟩
  exact abs_le.2 ⟨by linarith, by linarith⟩
<|/tool|>
<|A|>10<|/A|><|endoftext|>
```

```record
stage: 13.7
lane: absolute_value_interval_maximum
seed: 28
source: sampler
tool: lean
kind: value
tokens: 161
---
Split at the absolute-value corner to maximize $|x+17|$ on $[-41,-12]$.
<|tool|>lean
import Mathlib
theorem t : IsGreatest {v : ℝ | ∃ x : ℝ, -41 ≤ x ∧ x ≤ -12 ∧ v = |x + 17|} 24 := by
  refine ⟨⟨-41, by norm_num⟩, ?_⟩
  rintro v ⟨x, h1, h2, rfl⟩
  exact abs_le.2 ⟨by linarith, by linarith⟩
<|/tool|>
<|A|>24<|/A|><|endoftext|>
```

```record
stage: 13.7
lane: absolute_value_interval_maximum
seed: 25
source: sampler
tool: lean
kind: value
tokens: 145
---
Compare endpoint distances from the corner to maximize $|x|$ on $[-1,7]$.
<|tool|>lean
import Mathlib
theorem t : IsGreatest {v : ℝ | ∃ x : ℝ, -1 ≤ x ∧ x ≤ 7 ∧ v = |x|} 7 := by
  refine ⟨⟨7, by norm_num⟩, ?_⟩
  rintro v ⟨x, h1, h2, rfl⟩
  exact abs_le.2 ⟨by linarith, by linarith⟩
<|/tool|>
<|A|>7<|/A|><|endoftext|>
```

```record
stage: 13.7
lane: absolute_value_interval_maximum
seed: 174
source: sampler
tool: lean
kind: value
tokens: 162
---
For $-39 \leq x \leq -23$, find the maximum of $|x+24|$.
<|tool|>lean
import Mathlib
theorem t : IsGreatest {v : ℝ | ∃ x : ℝ, -39 ≤ x ∧ x ≤ -23 ∧ v = |x + 24|} 15 := by
  refine ⟨⟨-39, by norm_num⟩, ?_⟩
  rintro v ⟨x, h1, h2, rfl⟩
  exact abs_le.2 ⟨by linarith, by linarith⟩
<|/tool|>
<|A|>15<|/A|><|endoftext|>
```

```control
of: 13.7/1/sampler
wrong: 20
---
import Mathlib
theorem t : IsGreatest {v : ℝ | ∃ x : ℝ, -35 ≤ x ∧ x ≤ -13 ∧ v = |x + 16|} 20 := by
  refine ⟨⟨-35, by norm_num⟩, ?_⟩
  rintro v ⟨x, h1, h2, rfl⟩
  exact abs_le.2 ⟨by linarith, by linarith⟩
```

#### 13.8

`completed_square_minimum`:

Records: seeds 3, 269, 143, 314. Largest admitted record of seeds 1-400: seed 269, 144 tokens (v1 form: 150).

```lane
stage: 13.8
lane: completed_square_minimum
tool: lean
kind: value
type: int
hole-type: ℝ
op: completed_square_min(m1)
exclude: search('where it occurs', q)
exclude: search('equality point', q)
exclude: search('where equality holds', q)
```

```record
stage: 13.8
lane: completed_square_minimum
seed: 3
source: sampler
tool: lean
kind: value
tokens: 135
---
Complete the square to find the minimum of $x^2-14x+54$.
<|tool|>lean
import Mathlib
theorem t : IsLeast {v : ℝ | ∃ x : ℝ, v = x ^ 2 - 14 * x + 54} 5 := by
  refine ⟨⟨7, by norm_num⟩, ?_⟩
  rintro v ⟨x, rfl⟩
  nlinarith [sq_nonneg (2 * x - 14)]
<|/tool|>
<|A|>5<|/A|><|endoftext|>
```

```record
stage: 13.8
lane: completed_square_minimum
seed: 269
source: sampler
tool: lean
kind: value
tokens: 144
---
Use the square sign to find the minimum of $x^2+24x+134$.
<|tool|>lean
import Mathlib
theorem t : IsLeast {v : ℝ | ∃ x : ℝ, v = x ^ 2 + 24 * x + 134} (-10) := by
  refine ⟨⟨-12, by norm_num⟩, ?_⟩
  rintro v ⟨x, rfl⟩
  nlinarith [sq_nonneg (2 * x + 24)]
<|/tool|>
<|A|>−10<|/A|><|endoftext|>
```

```record
stage: 13.8
lane: completed_square_minimum
seed: 143
source: sampler
tool: lean
kind: value
tokens: 143
---
Complete the square to find the minimum of $x^2+22x+109$.
<|tool|>lean
import Mathlib
theorem t : IsLeast {v : ℝ | ∃ x : ℝ, v = x ^ 2 + 22 * x + 109} (-12) := by
  refine ⟨⟨-11, by norm_num⟩, ?_⟩
  rintro v ⟨x, rfl⟩
  nlinarith [sq_nonneg (2 * x + 22)]
<|/tool|>
<|A|>−12<|/A|><|endoftext|>
```

```record
stage: 13.8
lane: completed_square_minimum
seed: 314
source: sampler
tool: lean
kind: value
tokens: 127
---
Complete the square to find the minimum of $x^2-6x$.
<|tool|>lean
import Mathlib
theorem t : IsLeast {v : ℝ | ∃ x : ℝ, v = x ^ 2 - 6 * x} (-9) := by
  refine ⟨⟨3, by norm_num⟩, ?_⟩
  rintro v ⟨x, rfl⟩
  nlinarith [sq_nonneg (2 * x - 6)]
<|/tool|>
<|A|>−9<|/A|><|endoftext|>
```

```control
of: 13.8/3/sampler
wrong: 6
---
import Mathlib
theorem t : IsLeast {v : ℝ | ∃ x : ℝ, v = x ^ 2 - 14 * x + 54} 6 := by
  refine ⟨⟨7, by norm_num⟩, ?_⟩
  rintro v ⟨x, rfl⟩
  nlinarith [sq_nonneg (2 * x - 14)]
```

`completed_square_maximum`:

Records: seeds 12, 23, 52, 13. Largest admitted record of seeds 1-400: seed 23, 146 tokens (v1 form: 150).

```lane
stage: 13.8
lane: completed_square_maximum
tool: lean
kind: value
type: int
hole-type: ℝ
op: completed_square_max(m1)
exclude: search('where it occurs', q)
exclude: search('equality point', q)
exclude: search('where equality holds', q)
```

```record
stage: 13.8
lane: completed_square_maximum
seed: 12
source: sampler
tool: lean
kind: value
tokens: 134
---
Use the square sign to find the maximum of $-x^2-8x-7$.
<|tool|>lean
import Mathlib
theorem t : IsGreatest {v : ℝ | ∃ x : ℝ, v = -x ^ 2 - 8 * x - 7} 9 := by
  refine ⟨⟨-4, by norm_num⟩, ?_⟩
  rintro v ⟨x, rfl⟩
  nlinarith [sq_nonneg (-8 - 2 * x)]
<|/tool|>
<|A|>9<|/A|><|endoftext|>
```

```record
stage: 13.8
lane: completed_square_maximum
seed: 23
source: sampler
tool: lean
kind: value
tokens: 146
---
Use the square sign to find the maximum of $-x^2-20x-112$.
<|tool|>lean
import Mathlib
theorem t : IsGreatest {v : ℝ | ∃ x : ℝ, v = -x ^ 2 - 20 * x - 112} (-12) := by
  refine ⟨⟨-10, by norm_num⟩, ?_⟩
  rintro v ⟨x, rfl⟩
  nlinarith [sq_nonneg (-20 - 2 * x)]
<|/tool|>
<|A|>−12<|/A|><|endoftext|>
```

```record
stage: 13.8
lane: completed_square_maximum
seed: 52
source: sampler
tool: lean
kind: value
tokens: 144
---
Use the square sign to find the maximum of $-x^2-22x-110$.
<|tool|>lean
import Mathlib
theorem t : IsGreatest {v : ℝ | ∃ x : ℝ, v = -x ^ 2 - 22 * x - 110} 11 := by
  refine ⟨⟨-11, by norm_num⟩, ?_⟩
  rintro v ⟨x, rfl⟩
  nlinarith [sq_nonneg (-22 - 2 * x)]
<|/tool|>
<|A|>11<|/A|><|endoftext|>
```

```record
stage: 13.8
lane: completed_square_maximum
seed: 13
source: sampler
tool: lean
kind: value
tokens: 128
---
Complete the square to find the maximum of $-x^2-6x$.
<|tool|>lean
import Mathlib
theorem t : IsGreatest {v : ℝ | ∃ x : ℝ, v = -x ^ 2 - 6 * x} 9 := by
  refine ⟨⟨-3, by norm_num⟩, ?_⟩
  rintro v ⟨x, rfl⟩
  nlinarith [sq_nonneg (-6 - 2 * x)]
<|/tool|>
<|A|>9<|/A|><|endoftext|>
```

```control
of: 13.8/12/sampler
wrong: 10
---
import Mathlib
theorem t : IsGreatest {v : ℝ | ∃ x : ℝ, v = -x ^ 2 - 8 * x - 7} 10 := by
  refine ⟨⟨-4, by norm_num⟩, ?_⟩
  rintro v ⟨x, rfl⟩
  nlinarith [sq_nonneg (-8 - 2 * x)]
```

`sos_two_variable_minimum`:

Records: seeds 5, 209. Largest admitted record of seeds 1-400: seed 252, 188 tokens (v1 form: 190).

```lane
stage: 13.8
lane: sos_two_variable_minimum
tool: lean
kind: value
type: int
hole-type: ℝ
op: search(r'in \$x\$ and \$y\$', q) => completed_square_min(m3)
op: completed_square_min(m1)
exclude: search('where it occurs', q)
exclude: search('equality point', q)
exclude: search('where equality holds', q)
exclude: search('sum of squares and give', q)
```

```record
stage: 13.8
lane: sos_two_variable_minimum
seed: 5
source: sampler
tool: lean
kind: value
tokens: 184
---
Complete the square in $x$ and $y$ to find the minimum of $x^2+8x+y^2-24y+159$.
<|tool|>lean
import Mathlib
theorem t : IsLeast {v : ℝ | ∃ x y : ℝ, v = x ^ 2 + 8 * x + y ^ 2 - 24 * y + 159} (-1) := by
  refine ⟨⟨-4, 12, by norm_num⟩, ?_⟩
  rintro v ⟨x, y, rfl⟩
  nlinarith [sq_nonneg (2 * x + 8), sq_nonneg (2 * y - 24)]
<|/tool|>
<|A|>−1<|/A|><|endoftext|>
```

```record
stage: 13.8
lane: sos_two_variable_minimum
seed: 209
source: sampler
tool: lean
kind: value
tokens: 187
---
Complete the square in $x$ and $y$ to find the minimum of $x^2-20x+y^2+24y+237$.
<|tool|>lean
import Mathlib
theorem t : IsLeast {v : ℝ | ∃ x y : ℝ, v = x ^ 2 - 20 * x + y ^ 2 + 24 * y + 237} (-7) := by
  refine ⟨⟨10, -12, by norm_num⟩, ?_⟩
  rintro v ⟨x, y, rfl⟩
  nlinarith [sq_nonneg (2 * x - 20), sq_nonneg (2 * y + 24)]
<|/tool|>
<|A|>−7<|/A|><|endoftext|>
```

```record
stage: 13.8
lane: sos_two_variable_minimum
seed: 252
source: sampler
tool: lean
kind: value
tokens: 188
---
Complete the square in $x$ and $y$ to find the minimum of $x^2+24x+y^2-20y+241$.
<|tool|>lean
import Mathlib
theorem t : IsLeast {v : ℝ | ∃ x y : ℝ, v = x ^ 2 + 24 * x + y ^ 2 - 20 * y + 241} (-3) := by
  refine ⟨⟨-12, 10, by norm_num⟩, ?_⟩
  rintro v ⟨x, y, rfl⟩
  nlinarith [sq_nonneg (2 * x + 24), sq_nonneg (2 * y - 20)]
<|/tool|>
<|A|>−3<|/A|><|endoftext|>
```

```control
of: 13.8/5/sampler
wrong: 0
---
import Mathlib
theorem t : IsLeast {v : ℝ | ∃ x y : ℝ, v = x ^ 2 + 8 * x + y ^ 2 - 24 * y + 159} 0 := by
  refine ⟨⟨-4, 12, by norm_num⟩, ?_⟩
  rintro v ⟨x, y, rfl⟩
  nlinarith [sq_nonneg (2 * x + 8), sq_nonneg (2 * y - 24)]
```

### 5.3 Other negative checks (from the pilot, still true)

These were run by the pilot on the 3070 with the pilot's header; they explain
the design and are not part of the linted records.

- **A bound-only statement accepts a wrong value.** `∀ x : ℝ, 0 < x → 20 ≤ x + 121 / x`
  kernel-checks, while the minimum is 22. This is why the ∃ half (`IsLeast`) is
  required (STYLE.md §5.4 bans the one-sided form).
- **Hints are required.** Bare `nlinarith` without the hint list failed on 7 of 7
  records tried (13.1 seeds 1, 5, 7; 13.2 s5; 13.5 s5; 13.6 s5; 13.8 s5).
- **Other hint sets also pass.** 13.2 seed 1 closes with `sq_nonneg (x / 2 - y / 3)`
  as well as with the centred squares; 13.5 with `sq_nonneg (x - y)`. The proof is
  not unique by itself; the centred-square rule (C-B5, STYLE.md §5.5) makes it unique.
- **`field_simp` cannot use `x ≤ -2` to discharge `x ≠ 0`**, which is why 13.4
  reciprocal uses `div_le_iff_of_neg` and not a cancel fact.

## 6. Contract check

**What the question fixes.**

| part of the record | fixed by | how |
|---|---|---|
| `IsLeast` or `IsGreatest` | the question's sense word (minimum, minimize, smallest, lower bound, floor; maximum, maximize, upper bound) | every clean template states a sense; the ones that do not are excluded (§8 B-2) |
| carrier `ℝ` or `ℤ` | the lane | C-B3: ℝ for real variables and when the question is silent; ℤ for the finite pairing domain of 13.3 |
| binder names `x y z`, `σ` | the question's variable names; `σ` fixed for 13.3 | copied (STYLE.md §5.2) |
| conditions and their order | the question's domain, constraint and interval | C-B2 canonical order; only conditions the question states (§9 F-2) |
| `f` | the question's expression, transliterated term by term | C-B8 |
| the value `?v` | computed; it is not in the question | the one hole |
| witness | the equality point, computed | C-B6 |
| hypothesis names | position: `h1 … hn`, then `have` lines continue the count | STYLE.md §5.2 |
| closer and hints | the lane plus the witness | C-B5, C-B7 |

**Hidden choices, and how each is resolved.**

1. **Hint terms.** Several hint sets close the same goal (§5.3). Resolved by
   the lane's `hints:` table (STYLE.md §5.5): one `sq_nonneg (var − witness)`
   per variable, sign-normalized; the hints repeat values already written in
   the witness line.
2. **Witness when the equality set is not one point.** 13.1 ratio: every
   `x = y > 0` attains the minimum; the witness is `(1, 1)` (C-B6). 13.7 ties
   (both ends at the same distance from the corner): the left end, which is also
   the DSL `check:` line's choice (`inequality_strategy.py:618`).
3. **Permutation convention in 13.3.** σ acts on the second triple; the identity
   is `1`; the reversal is `Equiv.swap 0 2`.
4. **Condition order and `v = f` orientation.** Fixed by C-B2, not by the order of
   words in the question.
5. **Positivity in 13.2.** Two of the five two-variable templates ("Apply the
   Engel form … when $x+y=12$", "Find the sharp lower bound for … under
   $x+y=…$") and one three-variable template ("Apply the 3-variable Engel form …")
   do not say the variables are positive. The statement then has no `0 < x`
   conditions. The value is the same (Engel's form needs only positive
   denominators), and the question decides which statement is written, so this
   is not a hidden choice; §8 B-9 asks the sibling to state the domain in every
   template.
6. **Technique named in the question versus the Lean proof.** A question may say
   "use weighted AM-GM" or "Apply the Engel form"; the Lean proof is `nlinarith`
   with centred squares. The lane and the rules still fix the Lean text, so the
   target is unique. 13.3's "Use ordering (not brute force)" contradicts the
   `decide +kernel` proof and is excluded (§8 B-3). The general question is open
   (§10 Q1).

**Location-asking templates.** Some templates ask for the location, or for the
location and the value ("and where it occurs", "where is … smallest and what is
its value", "select the endpoint", "Choose the pairing"), while the DSL answer
is the value only. The guess would then answer a different question than the
one asked: an ungrounded target for the `<|A|>` span. These templates are
excluded from the tool channel (§8 B-1); no record in §5 uses one.

## 7. Phrase classes

The production bank of STYLE.md §2.1 (42 `lean` phrases) applies. None of its
phrases names a statement or proof shape, so none is excluded here. These
phrases must stay out of any later bank, because each implies a statement or
proof the records do not have:

| phrase | why it is excluded |
|---|---|
| "Prove the inequality in Lean." / "Prove the lower bound in Lean." | implies the ∀-only statement, which does not pin the value (§5.3) |
| "Prove it in Lean using AM-GM." / "… with Cauchy-Schwarz." | implies a named Mathlib lemma; the canonical proof is `nlinarith` |
| "Prove it in Lean with nlinarith." / "… by decide." | names a tactic; the tactic is fixed by the lane |
| "Prove the minimum and where it occurs in Lean." | implies a second hole (the location) |

## 8. Beside-stage requirements

Old stages are never edited (R1). Each defect is a requirement for the corrected
sibling stage. None of them blocks the whole of any lane: B-1, B-2 and B-3
block individual templates, which admission rejects (STYLE.md §6.3, template
exclusion); every lane keeps at least two clean templates (13.8 sos: one) and
status `record`. The others are DSL-only or learnability defects that do not
block the tool record. Line numbers are for `inequality_strategy.py`.

| id | requirement for the sibling stage | blocks | evidence |
|---|---|---|---|
| B-1 | The question asks for exactly what the answer holds. A template that asks for the location (the equality point, the endpoint, the pairing) or for a second output beside the value ("and where it occurs", "Write … as a sum of squares and give its minimum") either answers with every asked part or is not used. | **blocks those templates** | Draws in seeds 1-400 with such a template: 13.1 42/149, 26/131, 30/120; 13.2 33/209, 38/191; 13.3 80/209, 78/191; 13.4 40/209, 41/191; 13.5 86/400; 13.6 product 57/209; 13.7 69/400; 13.8 min 97/149, max 77/131, sos 95/120. Worst case 13.7:641 seed 3, "Check both pieces of $\|x+9\|$ and select the endpoint on $[-28,9]$": it never says maximize, asks for an endpoint (−28), and the answer is 19. 13.4:410/443 "Find the endpoint (value) controlling the maximum" answers the value, not the endpoint. |
| B-2 | Every template states the sense (minimum or maximum) and asks for the sharp value. "Bound" alone admits every upper bound, and in two lanes it admits the other extremum, which is also sharp. | **blocks those templates** | 13.7:639 "Use interval splitting to bound $\|x+21\|$ for $-24 \leq x ≤ -18$" (75/400 draws): the minimum 0 is also a sharp bound. 13.6:550 "Use symmetric reduction to bound $xy+yz+zx$" and :551 "Find the sharp pairwise-product bound" (69/191): with $x,y,z\ge 0$ the minimum 0 at $(t,0,0)$ is sharp too. 13.6:577 "Reduce the constraint $x+y=…$ to bound $xy$ from above" (29/209): any number ≥ the maximum is an upper bound. |
| B-3 | A template does not forbid the method the tool uses. | **blocks that template** (already under B-1) | 13.3:359 "Use ordering (not brute force) to find the …imum dot-product pairing": the Lean proof is `decide +kernel` over all 6 pairings. The template also asks for the pairing (B-1). |
| B-4 | A negative base is parenthesized before squaring in the trace: `(−15)²/2`, not `−15²/2`. | does not block (DSL only) | 13.5:511 and 13.6:589; §3 13.5 seed 2 and 13.6 seed 2 print `−15²/2 = 225/2`, which by standard precedence is −225/2. |
| B-5 | No identity line: a step that prints `289/2 = 289/2` or `x=y=17/2=17/2` is dropped. | does not block (DSL only) | 13.5:511-512, 13.6:589-590; §3 13.5 seed 1. |
| B-6 | A negative operand in a product or sum is parenthesized: `−7·(−6)`, `42+(−5)`, `\|−35−(−16)\|`. | does not block (DSL only) | 13.3:372-377, 13.4:459-460, 13.7:653-656; §3 13.3 seed 1 prints `−7·−6 = 42` and `42+−5+54`, while 13.7's own case line writes `−16−(−35)`. |
| B-7 | The instance space is large enough that the answer is not a lookup: at least a few hundred distinct instances per lane. | does not block | 13.1 reciprocal has 11 instances (`m ∈ 2..12`) and weighted has 9 (`m ∈ 2..10`); the §2 probe covers both whole spaces. 13.6 product 40, uvw 20; 13.4 reciprocal answers take 22 values. §3 13.1 seeds 1 and 3 are the same instance. The tool record is still correct; its guess is memorizable. |
| B-8 | The answer is not a one-step function of one question constant. | does not block | 13.1 ratio (13.1:166-167): the answer is always `c + 2` with `c` in the question (§3 13.1 seed 5: `+ 17` → 19). |
| B-9 | Every template states the domain and the sign conditions of the lane, so one lane has one statement shape. | does not block (the question still fixes the statement, §6 item 5) | 13.2:254/290/291 omit "positive"; 13.5:499/501 omit "real"; 13.5:500 "Find the attained square-sum minimum for real $x+y=17$" names the objective in words only. |
| B-10 | A weight of 1 is not printed as a divisor. | does not block (the statement copies `y ^ 2 / 1`, C-B8) | 13.2:249/285; §3 13.2 seeds 2 and 5 (`y^2/1`, `z^2/1`). |
| B-11 | The generator exports the IR of §4 (facts, value, witness, template id) as `cert_payload`, with an independent oracle. | does not block | `cert_payload` is `None` for all 8 substages. The 316 probe theorems with their 316 uniqueness theorems and the 2,238 recomputed values (§2) are the only independent certification of band 13 today. |

## 9. Conventions

The pilot's conventions C-B1 to C-B8 are adopted as written in
[STYLE.md Appendix A.2](../STYLE.md#a2-lean-bands-9-30): `IsLeast`/`IsGreatest`
∃-set form (C-B1), `IsGLB`/`IsLUB` for unattained bounds (C-B1a, not exercised
here), condition order (C-B2), carriers (C-B3), names `v`, `h1..`, `t` (C-B4),
centred-square hints (C-B5), witness rules (C-B6), closer by lane (C-B7),
division facts (C-B7a), transliterated expression and hole spelling (C-B8).
C-B9 is **superseded**: the guess is the DSL answer with U+2212 minus
(STYLE.md §3), so the pilot's `-1/13` is now `−1/13`. C-B5 is **amended** by
STYLE.md v2 §5.5: the hint lists are the per-lane `hints:` table of each lane
block (§5.1). C-B5 is **amended again** by W2A (§5.1): the symmetric lanes
13.5 and 13.6 hint the differences `x - y` (no centre), and 13.2 two variables
the Engel remainder `b * x - a * y`.

Family-specific conventions beyond STYLE.md:

| id | convention | reason | rejected alternative |
|---|---|---|---|
| F-1 | Admission keeps a per-lane allow-list of clean templates; B-1, B-2 and B-3 templates get no tool record. | STYLE.md §6.3 template exclusion; every lane keeps clean templates. | `beside` for the lanes (discards clean data); keeping the templates (the guess answers a different question). |
| F-2 | The set's conditions are exactly the conditions the question states. 13.2 writes `0 < x` only when the question says positive. | STYLE.md §5.2: every stated given is a hypothesis; the converse keeps the statement a function of the question. | The pilot's `0 < x ∧ 0 < y` on every 13.2 record, including seed 2, whose question never says positive: an invented hypothesis. |
| F-3 | A positivity fact is `have hN : 0 < e := by positivity`. Since W2A no record needs one: `field_simp` reads `0 < x` from the context itself (13.1, 58/58 distinct statements). | STYLE.md §5.1: an intermediate is `have hN : <fact> := by <tactic>`; positivity reads `0 < x` from the context (checked in v2: 13.1 weighted and ratio, 29/29 probe theorems). | The pilot's term proofs `pow_pos h1 2`, `div_pos h1 h2`: a second `have` form. |
| F-4 | 13.3 closes with `decide +kernel` in both the witness and the bound step. | STYLE.md §5.5: never plain `decide`. | The pilot's plain `decide`. |
| F-5 | Lane 13.2 `three_variable_engel_minimum` declares `wording: 3`. The template "Apply the 3-variable Engel form …" states 3 as part of the method's name, not as a given; the statement has three variables, which is the 3. Without the declaration L31 fails every draw of that template whose weights do not contain 3. The exemption also covers a weight 3, but every weight is a `#k` slot of the lane template, so a dropped weight still fails L32. | STYLE.md §8.4.1 (`wording:` with a reason). | Excluding the template (drops 39 clean draws); writing `Fin 3` into the statement (a statement the question does not have). |
| F-6 | Lane 13.4 `negative_reciprocal_endpoint` declares `wording: 0`. The template "After confirming $0$ is excluded, maximize $1/x$ on $[a,b]$" names 0 only to say it is outside the interval; the statement's bounds `a ≤ x ∧ x ≤ b` with b < 0 already exclude it. Every endpoint of this lane is negative, so no given 0 exists for the exemption to hide. | STYLE.md §8.4.1 (`wording:` with a reason). | Excluding the template (drops clean draws); adding `x ≠ 0` to the statement (a hypothesis implied by the bounds, one more conjunct). |

## 10. Open questions for the maintainer

1. **Technique words versus the Lean proof** (§6 item 6). A question that says
   "use AM-GM" gets an `nlinarith` proof. Is that acceptable in the tool channel,
   or should the sibling stages keep technique words out of the templates that
   feed the tool channel? The one outright contradiction (13.3 "not brute force")
   is already excluded.
2. **Statement comparison.** A reordered but equivalent statement (`B ∧ A`,
   `f = v`) is not definitionally equal to the canonical one. If the RL verifier
   compares statements up to defeq, a correct reordered proof gets no reward.
   Intended?
3. **Tiny instance spaces** (B-7). 13.1 has 9 and 11 instances. Keep the tool
   variant there (the Lean record is still correct), or wait for the sibling?

## 11. Not verified

- **Probe coverage.** The §2 probe ran `t` and `u` on up to 20 admitted draws
  per lane (316 statements), not on every admitted draw of seeds 1-400. For
  the two small 13.1 lanes that is the whole instance space. The other lanes
  rely on one proof text per lane and on the renderer's value check (2,238 of
  2,238).
- **Kernel time per body.** Per-theorem time against the 10 s budget of
  STYLE.md §6.1 was not measured. The largest probe file (40 theorems) took
  10.3 s wall on the shared 3070, so no single body is near the budget.
- **The allow-list does not exist.** Template exclusion needs the template id at
  admission (§4.3); the generator does not export it. The lane blocks carry the
  exclusion as `exclude:` predicates over the question text; they were checked
  against the template list at 13.1:146-150 … 13.8:743 by eye and by the linter
  (L66: each fires on some draws and on no record).
- **Review-only rules this file relies on** (STYLE.md §10): the hole is in a
  pinning position (`IsLeast`/`IsGreatest`); one proof text per lane up to
  instance numbers; the statement states the question's property; names,
  carrier types and literals per §5.2.
- **The IR** of §4 is a design, not code. The renderer read the question string;
  it did not read generator internals.
- **The pilot's negative checks in §5.3** ran under the old pinned header, not
  under `import Mathlib` alone; they were not re-run.
- **Controls** are regression tests (STYLE.md §5.4); that a wrong value is
  false follows from `u`, which the linter checks.
- **W2A (STYLE.md v2.1, 2026-09-26).** Hint templates written `± $1`
  (§12.1 step 14), and seven lanes moved to shorter proofs (§5.1). For those
  seven lanes the probe coverage is complete: every distinct admitted
  statement of seeds 1-400 (343) kernel-checked with the new proof text. The
  other nine lanes keep G3's 20-per-lane probe. W2A did not kernel-check the
  named-lemma alternatives of §5.1; their rejection rests on a token count of
  the instantiation line. The shorter forms make the proof text of 13.5 and
  13.6 constant across instances (no centre), which raises that lane's
  constant share in the DIVERSITY-1 sense; the witness still carries the
  instance. Lint: `lint_records.py --jobs 2
  band-13-inequalities/inequality-strategy.md` prints SUMMARY PASS,
  violations 0, exit 0.
