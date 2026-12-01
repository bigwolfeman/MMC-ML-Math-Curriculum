# Family: stage-13 inequality strategy — stages 13.1–13.8 (inequality_strategy.py)

## Family map

- File: `src/olympiad_data/generators/algebra/inequality_strategy.py` (one class per stage,
  `_Stage13Base`; registrations :138, :232, :306, :359, :435, :503, :572, :646).
- 13.1 AM-GM direct (`positive_reciprocal_minimum`, `weighted_am_gm_minimum`, `homogenized_ratio_minimum`)
- 13.2 Cauchy/Engel (`weighted_two_variable_minimum`, `three_variable_engel_minimum`)
- 13.3 rearrangement (`max_pairing`, `min_pairing`)
- 13.4 monotonic bounds (`linear_endpoint_bound`, `negative_reciprocal_endpoint`)
- 13.5 equality tracking (`fixed_sum_square_minimum`, `jensen_tangent_square_minimum`)
- 13.6 symmetric reduction (`fixed_sum_product_maximum`, `uvw_pairwise_sum_maximum`)
- 13.7 interval splitting (`absolute_value_interval_maximum`)
- 13.8 prove extremum (`completed_square_minimum/maximum`, `sos_two_variable_minimum`)

## Diagnosis

Math is mostly sound (real theorem applications, oracle-verified answers). Defects:

1. **`_lane()` is dead code theater** — inequality_strategy.py:103:
   ```python
   def _lane(rng, lanes): return lanes[0]
   ```
   Every `signals:` lane tag the file appears to sample is in fact the constant first entry.
   The lane "variety" in 13.1/13.4/13.5/13.6/13.7 signals lines never existed.
2. **Prose skeleton** — `signals:`/`legal_transform:` sentences on every stage, e.g.
   `legal_transform: reciprocal decreasing on x<0` (fails prose guard, lane-constant).
3. **Magic jumps** —
   - 13.1 `bound: x + 9,801/x >= 2*sqrt(9,801) = 198`: the square root is never extracted.
   - 13.3 `rewrite: selected sum=(a)*(x) + …` then `check: computed maximum=V`: the three
     products and their sum are never computed line-by-line.
   - 13.4 `check_endpoint: value at x=−1,000 is −99,993`: slope·endpoint+intercept unshown.
4. **Answer collapse (one lane)** — 13.1 `homogenized_ratio_minimum` is the constant 4 by
   construction, every sample.
5. **13.8 states the answer in the question** — `Prove the minimum of $(x - 9)^2 + 3$`: the
   completed square is GIVEN, so the answer is a literal copy of a question token. The skill
   (completing the square) is never exercised, and it's also missing from 12.x.
6. **Magnitude explosions** — `_POS_EDGES` up to 1000: 13.1 weighted lane emits
   `2x + 1,000,000,000/x^2` (m³); 13.2 minimum up to ~10¹⁰; 13.3 sums to ~3×10⁶;
   13.5/13.6 up to ~333,000. None of these stages is about magnitude.
7. 13.4/13.5 `check:` lines are restatements ("equality is attainable and gives V").

Current sample (13.1, from band_13/stage_13.1.md):

```text
<|5|> bound: x + 9,801/x >= 2*sqrt(9,801) = 198     ← √9801=99 invisible
<|6|> equality_case: x=99 makes x=9,801/x
<|7|> check: substitute x=99 gives 198              ← no arithmetic
```

## Exemplar traces (new grammar; arithmetic machine-verified)

### 13.1 AM-GM direct (k=m² with m ≤ 12; cube lane m ≤ 10)

Q: `For $x>0$, find the minimum of $x + 49/x$.`

```text
<|0|> given: x>0, f(x)=x+49/x
<|1|> goal: min f
<|2|> use: am_gm(x, 49/x): x+49/x ≥ 2√(x·49/x) = 2√49
<|3|> eval: 2√49 = 2·7 = 14
<|4|> eq_iff: x=49/x ← x²=49 → x=7 (x>0)
<|5|> check: f(7) = 7+49/7 = 7+7 = 14 ✓
<|6|> answer: 14
```

Lane: weighted.
Q: `For $x>0$, use weighted AM-GM to minimize $2x + 27/x^2$.`

```text
<|0|> given: x>0, f(x)=2x+27/x²
<|1|> goal: min f
<|2|> rw: 2x+27/x² = x+x+27/x²
<|3|> use: am_gm(x,x,27/x²): x+x+27/x² ≥ 3∛(x·x·27/x²) = 3∛27
<|4|> eval: 3∛27 = 3·3 = 9
<|5|> eq_iff: x=27/x² ← x³=27 → x=3
<|6|> check: f(3) = 2·3+27/9 = 6+3 = 9 ✓
<|7|> answer: 9
```

Lane: homogenized lane REDESIGNED — old constant-4 lane dies.
Q: `For $x,y>0$, minimize $x/y + y/x + 5$.`

```text
<|0|> given: x,y>0, f=x/y+y/x+5
<|1|> goal: min f
<|2|> sub: t=x/y → f = t+1/t+5, t>0
<|3|> use: am_gm(t, 1/t): t+1/t ≥ 2√(t·1/t) = 2
<|4|> eval: min f = 2+5 = 7
<|5|> eq_iff: t=1 ← t²=1, t>0 → x=y
<|6|> check: x=y: 1+1+5 = 7 ✓
<|7|> answer: 7
```

### 13.2 Cauchy/Engel (denominators ≤ 12, scale ≤ 6)

Q: `For positive $x,y$ with $x+y=10$, find the minimum of $x^2/2 + y^2/3$.`

```text
<|0|> given: x,y>0, x+y=10, f=x²/2+y²/3
<|1|> goal: min f
<|2|> gate: 2>0, 3>0
<|3|> use: engel(x²/2, y²/3): x²/2+y²/3 ≥ (x+y)²/(2+3)
<|4|> eval: 10²/5 = 100/5 = 20
<|5|> eq_iff: x/2=y/3 ← x=4, y=6: 4/2 = 2 = 6/3 ✓
<|6|> check: f(4,6) = 16/2+36/3 = 8+12 = 20 ✓
<|7|> answer: 20
```

Q: `For positive $x,y,z$ with $x+y+z=12$, find the minimum of $x^2/1 + y^2/2 + z^2/3$.`

```text
<|0|> given: x,y,z>0, x+y+z=12, f=x²/1+y²/2+z²/3
<|1|> goal: min f
<|2|> gate: 1>0, 2>0, 3>0
<|3|> use: engel(x²/1, y²/2, z²/3): f ≥ (x+y+z)²/(1+2+3)
<|4|> eval: 12²/6 = 144/6 = 24
<|5|> eq_iff: x/1=y/2=z/3 ← x=2, y=4, z=6: 2 = 4/2 = 6/3 ✓
<|6|> check: f(2,4,6) = 4+16/2+36/3 = 4+8+12 = 24 ✓
<|7|> answer: 24
```

(Both `eq_iff` witnesses hand-checked against the Lagrange condition; `check:` recomputes f at
the witness — a full independent verification the old trace never did.)

### 13.3 rearrangement (operands ≤ |24|; products shown; swap-test check)

Q: `Given sorted triples $(2,5,7)$ and $(3,4,9)$, find the maximum possible sum of paired products.`

```text
<|0|> given: (2,5,7) ↑, (3,4,9) ↑
<|1|> goal: max Σ paired products
<|2|> use: rearrangement: max ← same-order pairing
<|3|> eval: 2·3 = 6, 5·4 = 20, 7·9 = 63
<|4|> eval: 6+20+63 = 89
<|5|> check: swap 2↔5 partners: 2·4+5·3+7·9 = 8+15+63 = 86 ≤ 89 ✓
<|6|> answer: 89
```

Lane: min.
Q: `Choose the pairing that gives the minimum value for the two ordered triples $(2,5,7)$ and $(3,4,9)$.`

```text
<|0|> given: (2,5,7) ↑, (3,4,9) ↑
<|1|> goal: min Σ paired products
<|2|> use: rearrangement: min ← opposite-order pairing
<|3|> eval: 2·9 = 18, 5·4 = 20, 7·3 = 21
<|4|> eval: 18+20+21 = 59
<|5|> check: swap 2↔5 partners: 2·4+5·9+7·3 = 8+45+21 = 74 ≥ 59 ✓
<|6|> answer: 59
```

(The swap-test line is the exchange argument made concrete — one adjacent transposition,
computed, compared. Verified: all 6 permutations bracket [59, 89].)

### 13.4 monotonic bounds (slope ≤ |12|, endpoints ≤ |24|)

Q: `For $-2\le x\le 6$, find the maximum of $5x-3$.`

```text
<|0|> given: −2≤x≤6, f(x)=5x−3
<|1|> goal: max f
<|2|> gate: slope 5>0 → f increasing
<|3|> eval: f(6) = 5·6−3 = 30−3 = 27
<|4|> check: f(−2) = −10−3 = −13 < 27 ✓
<|5|> answer: 27
```

Q: `Use sign-aware monotonicity to maximize $1/x$ on $[-8,-2]$.`

```text
<|0|> given: −8≤x≤−2, f(x)=1/x
<|1|> goal: max f
<|2|> gate: 0∉[−8,−2] ✓
<|3|> rw: x<0 → 1/x decreasing → max at x=−8
<|4|> eval: f(−8) = −1/8
<|5|> check: −1/8 > f(−2) = −1/2 ✓
<|6|> answer: −1/8
```

(`check:` = other-endpoint comparison, an independent path replacing the old restatement.)

### 13.5 equality-case tracking (totals ≤ |20|)

Q: `Given real $x+y=10$, find the minimum of $x^2+y^2$.`

```text
<|0|> given: x,y∈R, x+y=10
<|1|> goal: min x²+y²
<|2|> use: qm_am(x,y): x²+y² ≥ (x+y)²/2
<|3|> eval: 10²/2 = 100/2 = 50
<|4|> eq_iff: x=y ← x=y=10/2=5
<|5|> check: 5²+5² = 25+25 = 50 ✓
<|6|> answer: 50
```

Q: `Given real $x+y+z=9$, find the minimum of $x^2+y^2+z^2$.`

```text
<|0|> given: x,y,z∈R, x+y+z=9
<|1|> goal: min x²+y²+z²
<|2|> use: qm_am(x,y,z): x²+y²+z² ≥ (x+y+z)²/3
<|3|> eval: 9²/3 = 81/3 = 27
<|4|> eq_iff: x=y=z ← x=y=z=9/3=3
<|5|> check: 3²·3 = 9·3 = 27 ✓
<|6|> answer: 27
```

(Fraction-answer sampling stays: total=7, n=2 → 49/2 with witness 7/2, verified 2·(7/2)²=49/2.
The `jensen_tangent` lane folds in as the n=3 axis — same skill, one lane.)

### 13.6 symmetric reduction (totals ≤ |20|; perturbation check)

Q: `For real $x,y$ with $x+y=14$, find the maximum of $xy$.`

```text
<|0|> given: x,y∈R, x+y=14
<|1|> goal: max xy
<|2|> rw: xy = ((x+y)²−(x−y)²)/4 ≤ (x+y)²/4
<|3|> eval: 14²/4 = 196/4 = 49
<|4|> eq_iff: x=y ← x=y=14/2=7
<|5|> check: 7·7 = 49; 6·8 = 48 < 49 ✓
<|6|> answer: 49
```

Q: `For nonnegative $x,y,z$ with $x+y+z=12$, find the maximum of $xy+yz+zx$.`

```text
<|0|> given: x,y,z≥0, x+y+z=12
<|1|> goal: max xy+yz+zx
<|2|> rw: (x+y+z)² = x²+y²+z²+2(xy+yz+zx)
<|3|> use: sos(x,y,z): x²+y²+z² ≥ xy+yz+zx
<|4|> rw: 12² = 144 ≥ 3(xy+yz+zx) → xy+yz+zx ≤ 144/3 = 48
<|5|> eq_iff: x=y=z ← x=y=z=12/3=4
<|6|> check: 3·4² = 48; (3,4,5) → 12+20+15 = 47 < 48 ✓
<|7|> answer: 48
```

(The perturbation half of each `check:` — a nearby integer point strictly below the bound —
is new, cheap, and verifies sharpness direction with data.)

### 13.7 interval splitting (center/gaps ≤ |24|)

Q: `For $-2\le x\le 9$, find the maximum of $|x-3|$.`

```text
<|0|> given: −2≤x≤9, f(x)=|x−3|
<|1|> goal: max f
<|2|> case: x≤3 → f=3−x, max at x=−2: 3−(−2)=5
<|3|> case: x≥3 → f=x−3, max at x=9: 9−3=6
<|4|> eval: max(5,6) = 6
<|5|> check: |9−3| = 6 > |−2−3| = 5 ✓
<|6|> answer: 6
```

(Second exemplar: center −4, interval [−10,−1]: gaps 6 and 3 → answer 6 at x=−10. Same shape.)

### 13.8 prove extremum — REDESIGN: question states the EXPANDED form

Q: `Find the minimum of $x^2-6x+11$ and where it occurs.`

```text
<|0|> given: f(x)=x²−6x+11
<|1|> goal: min f
<|2|> rw: x²−6x+11 = (x−3)²−9+11 = (x−3)²+2
<|3|> use: sq_nonneg(x−3): (x−3)² ≥ 0 → f ≥ 2
<|4|> eq_iff: x=3 ← (x−3)²=0
<|5|> check: f(3) = 9−18+11 = 2 ✓
<|6|> answer: 2
```

Lane: max lane.
Q: `Find the maximum of $-x^2-8x+3$.`

```text
<|0|> given: f(x)=−x²−8x+3
<|1|> goal: max f
<|2|> rw: −x²−8x+3 = −(x+4)²+16+3 = −(x+4)²+19
<|3|> use: sq_nonneg(x+4): −(x+4)² ≤ 0 → f ≤ 19
<|4|> eq_iff: x=−4 ← (x+4)²=0
<|5|> check: f(−4) = −16+32+3 = 19 ✓
<|6|> answer: 19
```

Lane: SOS lane.
Q: `Find the minimum of $x^2-4x+y^2+10y+30$.`

```text
<|0|> given: f=x²−4x+y²+10y+30
<|1|> goal: min f
<|2|> rw: f = (x−2)²−4+(y+5)²−25+30 = (x−2)²+(y+5)²+1
<|3|> use: sq_nonneg: (x−2)²≥0, (y+5)²≥0 → f ≥ 1
<|4|> eq_iff: x=2, y=−5 ← both squares =0
<|5|> check: f(2,−5) = 4−8+25−50+30 = 1 ✓
<|6|> answer: 1
```

(All three expansions sympy-verified. The answer is now DERIVED, not copied from the question —
this also plugs the completing-the-square gap flagged in the 12.x coverage report.)

## Lane redesign

- 13.1 `homogenized_ratio_minimum` (constant 4) DIES; replaced by the varied `x/y+y/x+c` lane.
- 13.5 `jensen_tangent_square_minimum` folds into `fixed_sum_square_minimum` as the n=3 axis
  (identical skill; the "Jensen" name was never executed anyway).
- 13.8 lanes keep their 3-way split (min / max / two-var SOS) but on expanded questions.
- All `signals:` lane tags die (they were `lanes[0]` constants — see `_lane` bug).
- Magnitude caps: m ≤ 12 (13.1), denominators ≤ 12 + scale ≤ 6 (13.2), operands ≤ |24|
  (13.3/13.4/13.7), totals ≤ |20| (13.5/13.6), vertex/constant ≤ |12| (13.8).
- Negative-slope / negative-interval / min-pairing variants are SAMPLING strata within the
  lanes above, not separate trace shapes.

## Coverage report

- **`_lane()` bug** (inequality_strategy.py:103–104) should be fixed or deleted regardless of
  the rewrite — it silently ignores its rng argument (evidence the lane-signal axis was never
  real). Ten call sites.
- MISSING skills in 13.1–13.8 band: (a) two-application chains (AM-GM then Cauchy) — nothing
  between one-theorem stages 13.1–13.8 and the liturgical 13.9–13.16; the 13.9–13.16 rebuild
  (see family_13.9-16 doc) should own multi-step; (b) inequality DIRECTION errors as reject
  lanes (apply AM-GM to a possibly-negative operand, gate fails with data) — natural ≤15%
  reject lane for 13.1/13.2; (c) triangle inequality entirely absent from 13.x.
- 13.4 and 13.7 overlap (both endpoint-comparison on intervals); acceptable since 13.7 adds
  the corner split, but implementation should keep 13.7's questions centered on |·|.

## Cert-oracle notes

Oracle: `_check_stage13_strategy` (oracles/algebra.py:361-491), problem_type-keyed:

- `positive_reciprocal_minimum` / `weighted_am_gm_minimum`: parses `expression=x + k/x` from
  `given:` and the witness from `equality_case: x=(m) makes|balances` — REFUTES if m²≠k / m³≠k.
  New surface moves the witness to `eq_iff:` → **ORACLE-UPDATE** (regex retarget; keep the
  square/cube refutation).
- `homogenized_ratio_minimum`: expects constant 4 → lane dies → **ORACLE-UPDATE** (new lane:
  parse c from `x/y+y/x+c`, expected c+2).
- `weighted_two_variable_minimum` / `three_variable_engel_minimum`: reads weights from `goal:`
  denominators and total from `given:` — new trace keeps both in `given:` (f=… moved into
  given) → **ORACLE-UPDATE** (parse given, not goal).
- `max_pairing`/`min_pairing`: reads triple from `given:` and pairing from
  `rewrite: selected sum=`; new pairing lives in `eval: 2·3 = 6, …` → **ORACLE-UPDATE**;
  keep the full-permutation refutation (it is the strongest checker in this family).
- `linear_endpoint_bound`: parses `check_endpoint:`; new = `eval: f(6) = …` → **ORACLE-UPDATE**.
- `absolute_value_interval_maximum` (13.7): center parsed from `signals: … x=` — signals dies;
  center is in the question and in both `case:` lines → **ORACLE-UPDATE**.
- `completed_square_*` (13.8): currently reads `check: minimum=V` (trusts the trace!). The
  redesign REQUIRES the oracle to complete the square from the given quadratic itself —
  a genuine verification upgrade → **ORACLE-UPDATE** (parse `given: f(x)=ax²+bx+c`, expected
  k = c − b²/4 for monic min lanes, etc.).
- `fixed_sum_*` (13.5/13.6): parse totals from `given:` — format unchanged → **KEEP-PARSEABLE**
  (only the `x+y+z=` regex tail must tolerate `, f=…` continuations if given carries f).
