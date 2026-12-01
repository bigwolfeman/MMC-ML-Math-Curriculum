# Family: stage-14 FE strategy — stages 14.1–14.8 (functional_equation_strategy.py)

## Family map

- File: `src/olympiad_data/generators/algebra/functional_equation_strategy.py` (one class per
  stage; registrations :161, :268, :412, :552, :680, :780, :935, :1050).
- 14.1 plug identity values (`zero_reveals_constant`, `integer_codomain_check`, `positive_domain_legality`)
- 14.2 compare substitutions (`shift_difference_telescopes`, `two_anchor_linear_value`, `backward_shift_legality`)
- 14.3 injective/surjective (`injective_collapse`, `surjective_missing_preimage`, `bijective_inverse_lookup`)
- 14.4 parity/additivity (`additive_integer_value` 5, `odd_function_negation` 5, `zero_from_additivity` 2 — `_weighted_lane`)
- 14.5 constrained Cauchy (`multiplicative_from_addition` 5, `nonzero_f0_forced` 1, `zero_solution_degeneracy` 1)
- 14.6 finite tables (`iterate_finite_table`, `compose_two_tables`, `fixed_point_orbit`, `inverse_table_lookup`)
- 14.7 branch constraints (`piecewise_continuity_parameter` 5, `piecewise_branch_value` 5, `domain_gap_reject` 2)
- 14.8 prove uniqueness (`linear_function_unique`, `affine_degeneracy_branch`)

Working-tree baseline honored: `_weighted_lane` (14.4/14.5/14.7) and `_MULT_PAIRS` answer cap
(:48-54) are treated as given; this design builds on top.

## Diagnosis

Real math, varied answers (ans 11–28 for most lanes). Defects:

1. **`zero_solution_degeneracy` ungrounded-n is STILL LIVE** (functional_equation_strategy.py:700-723).
   The `_weighted_lane` fix demoted the lane to 1/7 but the question templates still say
   "Determine $f(n)$ for $n>0$" while the TRACE emits `goal: find f(9)` with n=rng.choice(_POS)
   never stated. This is the exact free-run Bayes-guess bug the proposal documents (model
   predicted '9' at p=0.653). The answer (0) hides it from gen_em. Fix in exemplar below:
   the question states the query point.
2. **Prose skeleton**: `signals:`/`legal_transform:`/`claim: P_…`/`prove_leaf: L_…` label soup
   on every lane; `derive_property:`/`use_property:` sentences.
3. **Magic jumps**:
   - 14.6 iterate lanes: k up to 1,000 with `rewrite: reduce exponent … by detected cycle
     length when possible` — the cycle is never found, the mod is never computed; the
     answer materializes from a hidden Python loop.
   - 14.2 telescoping: `rewrite: f(n)-f(0)=n*(d)` fine, but n up to 1,000 with no shown product.
4. **Fixed tables**: 14.3 `bijective_inverse_lookup` and 14.6 `inverse_table_lookup` /
   `fixed_point_orbit` hardcode ONE table ({0:2,1:0,2:1} / {0:0,1:2,2:1}) — answer entropy
   equals the 3 query choices; the table-reading skill sees one table forever.
5. **14.7 continuity lane answer is a question literal**: boundary at 0 makes c = the left
   intercept verbatim (`f(x)=−3x+7 (x<0) … c=7`). Selection skill only, no computation.
6. **Magnitudes**: `_EDGES`/`_POS` up to ±1000 → 14.2 answers to ~10⁵ (start±1000 + 1000·100);
   14.8 similar. Cap pools at |24| anchors / n ≤ 12.

## Exemplar traces (new grammar; arithmetic machine-verified)

### 14.1 plug identity values

Q: `For all real $x$, $f(x)+f(0)=x+8$. Find $f(0)$.`

```text
<|0|> given: f(x)+f(0) = x+8 ∀x∈R
<|1|> goal: f(0)
<|2|> sub: x=0 → f(0)+f(0) = 0+8
<|3|> rw: 2f(0) = 8 → f(0) = 8/2 = 4
<|4|> check: x=2: f(2) = 2+8−4 = 6; 6+4 = 10 = 2+8 ✓
<|5|> answer: 4
```

Lane: codomain reject lane.
Q: `For $f:Z\to Z$, $f(x)+f(0)=x+7$ for all integers $x$. Determine $f(0)$ or prove none exists.`

```text
<|0|> given: f:Z→Z, f(x)+f(0) = x+7 ∀x∈Z
<|1|> goal: f(0) ∨ none
<|2|> sub: x=0 → 2f(0) = 7
<|3|> rw: f(0) = 7/2
<|4|> gate: 7/2 ∈ Z? 7 = 2·3+1 ✗
<|5|> qed: 2∤7 → no integer solution
<|6|> answer: no integer solution
```

### 14.2 compare substitutions (anchors ≤ |24|, n ≤ 12)

Q: `If $f(0)=4$ and $f(x+1)-f(x)=9$ for integers $x\ge 0$, find $f(6)$.`

```text
<|0|> given: f(0)=4, f(x+1)−f(x)=9 ∀x∈Z
<|1|> goal: f(6)
<|2|> rw: f(6)−f(0) = Σ₀⁵(f(x+1)−f(x)) = 6·9
<|3|> eval: 6·9 = 54
<|4|> rw: f(6) = 4+54 = 58
<|5|> check: f(1) = 4+9 = 13; 13+5·9 = 13+45 = 58 ✓
<|6|> answer: 58
```

Lane: two anchors.
Q: `For affine-step $f$ on integers, $f(2)=5$ and $f(6)=25$. Find $f(9)$.`

```text
<|0|> given: f affine on Z, f(2)=5, f(6)=25
<|1|> goal: f(9)
<|2|> eval: step = (25−5)/(6−2) = 20/4 = 5
<|3|> rw: f(9) = f(6)+5·(9−6)
<|4|> eval: 25+5·3 = 25+15 = 40
<|5|> check: f(2)+5·(9−2) = 5+35 = 40 ✓
<|6|> answer: 40
```

(`check:` propagates from the OTHER anchor — two independent paths must agree. The
`backward_shift_legality` lane is the same trace with a negative target; keep as stratum.)

### 14.3 injective/surjective

Q: `An injective function satisfies $f(3x+2)=f(x-4)$. Solve for $x$.`

```text
<|0|> given: f injective, f(3x+2)=f(x−4)
<|1|> goal: x
<|2|> use: inj(f): f(a)=f(b) → a=b
<|3|> rw: 3x+2 = x−4
<|4|> rw: 2x = −6 → x = −3
<|5|> check: 3·(−3)+2 = −7 = −3−4 ✓
<|6|> answer: −3
```

Lane: surjective table — aligned with the proposal's 14.10 fact/gate discipline.
Q: `A surjective $f:\{0,1,2\}\to\{0,1,2\}$ has $f(0)=2$, $f(2)=0$. Find $f(1)$.`

```text
<|0|> given: f:{0,1,2}→{0,1,2} onto, f(0)=2, f(2)=0
<|1|> goal: f(1)
<|2|> fact F1: used = {2,0}, missing = {1}
<|3|> gate: onto → every value hit  [F1]
<|4|> rw: f(1) = 1
<|5|> check: ran = {2,0,1} = {0,1,2} ✓
<|6|> answer: 1
```

(Bijective inverse lane: SAMPLE the table from all 6 permutations — the current constant
table is defect 4.)

### 14.4 parity/additivity

Q: `If $f$ is additive on integers and $f(1)=-7$, find $f(5)$.`

```text
<|0|> given: f(a+b)=f(a)+f(b), f(1)=−7
<|1|> goal: f(5)
<|2|> rw: f(5) = f(1+1+1+1+1) = 5·f(1)
<|3|> eval: 5·(−7) = −35
<|4|> check: f(2) = 2·(−7) = −14; f(2)+f(3) = −14−21 = −35 ✓
<|5|> answer: −35
```

Lane: odd lane.
Q: `An odd function has $f(4)=-9$. Find $f(-4)$.`

```text
<|0|> given: f odd, f(4)=−9
<|1|> goal: f(−4)
<|2|> use: odd(f): f(−x)=−f(x)
<|3|> rw: f(−4) = −f(4) = −(−9) = 9
<|4|> check: f(−4)+f(4) = 9−9 = 0 ✓
<|5|> answer: 9
```

(zero_from_additivity keeps its 2/12 weight; trace = `sub: a=0,b=0 → f(0)=f(0)+f(0)`,
`rw: f(0)=0`, `check: 0+0=0 ✓`.)

### 14.5 constrained Cauchy

Q: `On nonnegative integers, $f(a+b)=f(a)f(b)$ and $f(1)=3$. Find $f(4)$.`

```text
<|0|> given: f(a+b)=f(a)f(b) on N, f(1)=3
<|1|> goal: f(4)
<|2|> rw: f(4) = f(1)⁴ = 3⁴
<|3|> eval: 3² = 9; 9² = 81
<|4|> check: f(2) = 3·3 = 9; f(4) = f(2)f(2) = 9·9 = 81 ✓
<|5|> answer: 81
```

`nonzero_f0_forced`: ADOPT the proposal's exemplar verbatim (f(1)=−100 → gate ÷(−100) →
f(0)=1, check by back-substitution).

Lane: zero-degeneracy lane, ungrounded-n FIXED — the query point is now stated.
Q: `On nonnegative integers, $f(a+b)=f(a)f(b)$ and $f(1)=0$. Find $f(6)$.`

```text
<|0|> given: f(a+b)=f(a)f(b) on N, f(1)=0
<|1|> goal: f(6)
<|2|> rw: f(6) = f(1)·f(5) = 0·f(5)
<|3|> eval: 0·f(5) = 0
<|4|> check: f(2) = 0·0 = 0; f(3) = 0·f(2) = 0 ✓
<|5|> answer: 0
```

(Per the proposal's answer-collapse recipe, this stays a c=0 sample INSIDE the multiplicative
family — same question surface, c and the query point always stated. Weight ≤15%.)

### 14.6 finite tables — cycle reduction SHOWN

Q: `For domain $\{0,1,2\}$ with $f(0)=1$, $f(1)=2$, $f(2)=0$, find $f^{100}(1)$.`

```text
<|0|> given: f={0↦1, 1↦2, 2↦0}, k=100
<|1|> goal: f¹⁰⁰(1)
<|2|> rw: orbit(1): 1→2→0→1, cycle len 3
<|3|> eval: 100 = 3·33+1 → 100 ≡ 1 (mod 3)
<|4|> rw: f¹⁰⁰(1) = f¹(1) = 2
<|5|> check: f³(1) = 1 ✓; 3·33+1 = 100 ✓
<|6|> answer: 2
```

Lane: composition.
Q: `For domain $\{0,1,2\}$, $f(0)=2$, $f(1)=0$, $f(2)=1$ and $g(0)=1$, $g(1)=2$, $g(2)=0$. Find $f(g(2))$.`

```text
<|0|> given: f={0↦2, 1↦0, 2↦1}, g={0↦1, 1↦2, 2↦0}
<|1|> goal: f(g(2))
<|2|> inv: g(2)=0
<|3|> inv: f(0)=2
<|4|> check: 2 ∈ {0,1,2} ✓
<|5|> answer: 2
```

(All tables SAMPLED from the 6 permutations + non-bijective maps for the preimage-reject
stratum; the two hardcoded tables die. k pool stays ≤ 1,000 — large k is now fine because
the mod arithmetic is shown, and that IS the skill.)

### 14.7 branch constraints

Q: `Let $f(x)=2x+7$ for $x<0$ and $f(x)=-3x+1$ for $x\ge 0$. Find $f(-4)$.`

```text
<|0|> given: f(x)=2x+7 (x<0), f(x)=−3x+1 (x≥0)
<|1|> goal: f(−4)
<|2|> case: −4<0 → f(−4) = 2·(−4)+7
<|3|> eval: −8+7 = −1
<|4|> check: −4<0 ✓ (left branch)
<|5|> answer: −1
```

Lane: continuity lane REDESIGNED — boundary moves off 0 so c is computed, not copied.
Q: `Let $f(x)=4x-1$ for $x<2$ and $f(x)=3x+c$ for $x\ge 2$. If $f$ is continuous at $2$, find $c$.`

```text
<|0|> given: f(x)=4x−1 (x<2), f(x)=3x+c (x≥2), continuous at 2
<|1|> goal: c
<|2|> eval: left(2) = 4·2−1 = 8−1 = 7
<|3|> rw: 3·2+c = 7 → 6+c = 7 → c = 1
<|4|> check: right(2) = 6+1 = 7 = left(2) ✓
<|5|> answer: 1
```

(domain_gap_reject keeps its 2/12 weight: `gate: 0<0 ✗, 0>0 ✗`, `qed: no branch contains 0`,
answer `undefined`.)

### 14.8 prove uniqueness

Q: `A linear function satisfies $f(0)=-2$ and $f(1)=4$. Find $f(7)$ and justify uniqueness.`

```text
<|0|> given: f affine, f(0)=−2, f(1)=4
<|1|> goal: f(7)
<|2|> eval: slope = 4−(−2) = 6
<|3|> rw: f(x) = 6x−2
<|4|> eval: f(7) = 6·7−2 = 42−2 = 40
<|5|> check: f(0) = −2 ✓; f(1) = 6−2 = 4 ✓
<|6|> answer: 40
```

Degeneracy strata (≤15% combined), affine data with t=0:
- inconsistent: `given: f affine, f(0)=3, f(0)=8` → `gate: 3≠8 ✗` → `qed: contradictory data`
  → `answer: no such affine function`.
- not unique: `given: f affine, f(0)=3` only → `qed: slope free → f(5) not forced` →
  `answer: not unique`. (State the DEGENERATE data honestly in the question — the current
  template prints `f(0)=3` twice, which reads as a typo, not a math situation.)

## Lane redesign

- All lanes survive; changes are grounding + variety + weights:
  - 14.5 `zero_solution_degeneracy`: query point stated (kills the live ungrounded-n bug).
  - 14.3/14.6 fixed tables → sampled permutations.
  - 14.7 continuity boundary sampled from {−3..3}\{0} (c stays computed).
  - 14.6 iterate lane: cycle-reduction arithmetic shown; this makes big k a feature.
- `claim:`/`prove_leaf:`/`use_property:`/`derive_property:` skeleton dies; the fe_candidate
  witness content the 14.2 prove_leaf carried (candidate + equation + witness interval) is
  fully reconstructible from `given:` + `rw:` lines.
- Magnitude caps: anchors/intercepts |≤24|, slopes |≤12|, telescoping n ≤ 12 (14.2),
  targets |≤12| (14.8).

## Coverage report

- 14.3's `surjective_missing_preimage` vs 14.10's preimage-legality (olympiad_expansion
  band): after both rewrites they share the fact/gate/inv shape — INTENDED (14.3 is the
  skill seed, 14.10 the move-legality discipline). Implementation should reuse one builder.
- MISSING in 14.1–14.8: substitution into two-variable FEs beyond x=0 (e.g. y↦x swap
  symmetry, P(x,y) vs P(y,x) comparison) — the single most common real-olympiad FE opener.
  14.9's dependency-graph stage gestures at it but never executes a swap. Recommend a lane
  in 14.2 (`compare substitutions`) doing P(x,y)−P(y,x) elimination on f(x+y)=f(x)+g(y)-type
  surfaces.
- 14.8 not_unique/inconsistent strata currently print contradictory data as `f(0)=a, f(0)=b`
  — question surface must present it as deliberately contradictory data ("two measurements"),
  else it trains that malformed questions are normal.

## Cert-oracle notes

`_check_stage14_strategy` (oracles/algebra.py:494-687), problem_type-keyed — richest oracle
family in the band; every checker recomputes the expected answer from `given:`+`goal:` regexes:

- `zero_reveals_constant`/`integer_codomain_check`: parse `=x(±k) for all` → new given uses
  `∀x∈R` → **ORACLE-UPDATE** (regex only).
- `shift_difference_telescopes`: parses `f(0)=(s), f(x+1)-f(x)=(d)` + goal `f(n)` →
  **KEEP-PARSEABLE** (given format unchanged; goal unchanged).
- `surjective_missing_preimage`/`bijective_inverse_lookup`: parse `f(i)=v` pairs → new
  `f={0↦2,…}` table format → **ORACLE-UPDATE** (accept both `f(i)=v` and `i↦v`; keep the
  uniqueness/consistency refutations).
- `injective_collapse`: parses `f(A)=f(B)` affine sides → **KEEP-PARSEABLE**.
- `odd_function_negation`/`additive_integer_value`/`zero_from_additivity`: given regexes
  survive → **KEEP-PARSEABLE**.
- `multiplicative_from_addition`/`zero_solution_degeneracy`/`nonzero_f0_forced`: parse
  `f(1)=(c)` + goal `f(n)` → zero-degeneracy currently returns UNKNOWN when the goal's n
  isn't parseable; with the grounded query point the oracle actually engages →
  **KEEP-PARSEABLE + net cert gain**.
- `compose_two_tables`/`iterate_finite_table`/`fixed_point_orbit`/`inverse_table_lookup`:
  table parsing (`_parse_tables`) reads `f(k)=v` — same ↦-format note → **ORACLE-UPDATE**.
  The iterate checker executes the loop itself, so the new cycle-reduction lines don't need
  oracle changes beyond parsing.
- `piecewise_*`: parse `f(x)=(rule) for x<0; … x>=0` — boundary moves off 0 →
  **ORACLE-UPDATE** (parse boundary a; continuity expected = left(a)−right_slope·a).
- `linear_function_unique`/`affine_degeneracy_branch`: parse `f is (linear|affine), f(0)=…`
  → **KEEP-PARSEABLE** (keep t=0 branch logic; new given drops the duplicated `f(0)` print).
- FE-oracle trap from the brief confirmed for the OTHER file (functional_equations.py checks
  answer-line equality only, and :367 pins stage 14.10); the algebra.py stage-14 checkers
  above DO recompute — rely on them, not the functional_equations.py surface.
