# Band D — Stages 52.x (Analysis) & 53.x (Probability/Stats) Redesign

Builders: `_build_analysis_data` (rounded_closure.py:1565),
`_build_probability_stats_data` (:1691). Shared defects apply.

## 1. Diagnosis

| Stage | Title | Ans | Defect beyond shared |
|---|---|---|---|
| 52.1 | Sequence Limit Witnesses | 4 | `N=` printed in question (D2); witness formula ignores the shift s (valid but never minimal — unexplained slack) |
| 52.2 | Monotone Bounded | 3 | constant-ish `increasing`; direction hardcoded "increasing" in item |
| 52.3 | Epsilon Delta Linear | 4 | `delta=` printed (D2); integer-division delta (`epsilon//slope`) is silently non-tight |
| 52.4 | Continuity Classification | 3 | `class=` printed IN THE QUESTION — verdict is a copy |
| 52.5 | Sup/Inf Ledgers | 3 | answer "lo,hi" = the interval endpoints printed in question; attainment (the actual content) ignored by the answer |
| 52.6 | Series Test Atoms | 3 | `converges=True/False` printed (D2) |
| 52.6.1 | Geometric Series Gate | 2 | same; also **latent code smell**: 52.6.1–.4 fall through the first if/elif chain's `else` and get overwritten below (rounded_closure.py:1633-1687) — works, but the else-computed item is dead work |
| 52.6.2 | Finite Geometric Sum | 4 | `sum=` printed (D2) — otherwise the best lane in the band |
| 52.6.3 | p-Series Threshold | 2 | `converges=` printed |
| 52.6.4 | Comparison Series Gate | 3 | `conclusion=` printed |
| 53.1 | Bayes Odds | 4 | `posterior_odds=` printed (D2) |
| 53.2 | Independence vs Disjointness | 3 | data printed w/o verdict — actually the healthiest question surface in 53; trace still shows zero computation |
| 53.3 | Variance Assembly | 3 | `variance_num=` printed (D2); n²·Var convention unexplained anywhere |
| 53.4 | Distribution Support | 2 | `in_support=` printed; the "probability" skill is an interval check |
| 53.5 | Estimator/Interval | 1 | answer = mean_num = `sum(sample)` — sum printed; margin sampled but unused by answer |
| 53.6 | CLT Standardization | 3 | answer = z numerator only; `z_num` not printed but trace shows no computation (magic jump) |

## 2. Lane redesign

- **52.1**: question states a_n = L + c/(n+s) and ε as a fraction; answer =
  the MINIMAL N (compute c/ε − s exactly, ceil). Teaching minimality makes
  N a nontrivial function of all three parameters (current formula drops s).
- **52.2**: answer = the limit value (varies), with monotonicity and bound
  as gates: a_{n+1}−a_n>0 shown once symbolically instantiated at n=1, bound
  c shown, `use: monotone_bounded → lim = sup = c`. Direction sampled
  (increasing/decreasing via c·n/(n+s) vs c+c/(n+s)).
- **52.3**: answer = δ as an exact fraction ε/|m| (not floor). Reject lane:
  m=0 → any δ works, answer `any` (~10%).
- **52.4**: KEEP the 3-way verdict (it varies and is the skill) but the
  question states only left/right/point VALUES, never `class=`. Trace does
  the two comparisons explicitly.
- **52.5**: answer = attainment pattern with values, e.g. `inf=2 not
  attained, sup=9 attained` compressed to `2:open,9:closed` — or better,
  two lanes: "give sup and whether attained" (answer `9,attained`).
  Openness data must come from interval notation in the question ("(2,9]").
- **52.6 family**: fold 52.6.1 into 52.6 (they are the same ratio test);
  keep .2 (finite sum — real computation), .3 (p-threshold), .4
  (comparison). Answers: verdicts vary with data; .2 = exact fraction.
- **53.1**: answer = posterior odds in lowest terms (adds a gcd-reduce
  step). Question states prior odds and likelihood ratio only.
- **53.2**: keep 3-way verdict; trace computes |A∩B|·|Ω| vs |A|·|B| both
  sides numerically.
- **53.3**: answer = population variance as an exact fraction (drop the
  n²-scaled integer convention — it's an unexplained encoding the model
  cannot ground; Fraction arithmetic is in-distribution for stages 3+).
- **53.4**: answer = P(X=k) as an exact fraction C(n,k)p^k(1−p)^{n−k}
  (in-support), `0` (out of support, gate shown). Real probability, varied.
- **53.5**: answer = sample mean as exact fraction; second lane: does the
  observed mean fall inside [μ−margin, μ+margin] → verdict with the
  comparison shown; margin finally used.
- **53.6**: answer = z when nσ² is a perfect square (sample to guarantee),
  else the standardized pair `(x−nμ, √(nσ²))`. Trace computes numerator,
  denominator, and quotient.
- **Dies:** 52.6.1 (dup of 52.6). Everything else survives with surgery.

## 3. Exemplar traces (arithmetic verified)

### 52.1 minimal limit witness

Q: "a_n = 2 + 5/(n+1). Find the least N such that |a_n−2| < 1/10 for all
n ≥ N."
```text
<|0|> given: a_n=2+5/(n+1), L=2, ε=1/10
<|1|> goal: min N
<|2|> rw: |a_n−2|=5/(n+1)
<|3|> rw: 5/(n+1)<1/10 ↔ n+1>50
<|4|> rw: n≥50
<|5|> wit: N=50
<|6|> check: n=50 → 5/51<1/10 ↔ 50<51 ✓
<|7|> answer: 50
```
Second sample: a_n = 3 + 7/(n+2), ε=1/3 → 7/(n+2)<1/3 ↔ n+2>21 ↔ n≥20,
N=20; check 7/22<1/3 ↔ 21<22 ✓.

### 52.3 ε–δ for linear maps

Q: "f(x)=3x. Given ε=6, find the largest δ such that |x−a|<δ forces
|f(x)−f(a)|<6."
```text
<|0|> given: f(x)=3x, ε=6
<|1|> goal: δ
<|2|> rw: |3x−3a|=3|x−a|
<|3|> rw: 3|x−a|<6 ↔ |x−a|<2
<|4|> wit: δ=2
<|5|> check: |x−a|<2 → 3|x−a|<6 ✓
<|6|> answer: 2
```
Second: m=−4, ε=10 → δ=10/4=5/2 (fraction answer).

### 52.4 continuity classification (verdict lane, data-driven)

Q: "At x=c a function has left limit 2, right limit 2, and value f(c)=3.
Classify the point: continuous, removable, or jump."
```text
<|0|> given: lim⁻=2, lim⁺=2, f(c)=3
<|1|> goal: classify
<|2|> gate: 2=2 → limit exists, =2
<|3|> gate: 2≠3 → limit≠value
<|4|> case: limit exists ∧ ≠value → removable
<|5|> check: 2=2 ✓, 2≠3 ✓
<|6|> answer: removable
```
Jump sample: lim⁻=1, lim⁺=4 → `gate: 1≠4 → no limit` → answer `jump`.

### 52.6.2 finite geometric sum (kept nearly as-is, computed in-trace)

Q: "Sum the first 5 terms of the geometric series with first term 1 and
ratio 1/2."
```text
<|0|> given: a=1, r=1/2, k=5
<|1|> goal: Σ_{i<5} a·r^i
<|2|> gate: r=1/2≠1
<|3|> use: geo_sum(1,1/2,5): S=(1−(1/2)^5)/(1−1/2)
<|4|> eval: (1/2)^5=1/32
<|5|> rw: S=(1−1/32)/(1/2)=(31/32)·2=31/16
<|6|> check: 1+1/2+1/4+1/8+1/16=16/16+8/16+4/16+2/16+1/16=31/16 ✓
<|7|> answer: 31/16
```

### 53.1 Bayes odds with reduction

Q: "Prior odds 2:3; likelihood ratio 5:2. Give the posterior odds in
lowest terms."
```text
<|0|> given: prior=2:3, LR=5:2
<|1|> goal: posterior odds
<|2|> use: bayes_odds: post = (2·5):(3·2)
<|3|> eval: 2·5=10, 3·2=6
<|4|> rw: gcd(10,6)=2 → 10:6=5:3
<|5|> check: 5·2=10 ✓, 3·2=6 ✓
<|6|> answer: 5:3
```
Second: prior 1:4, LR 3:1 → 3:4 (gcd 1, reduce step shows gcd=1).

### 53.2 independence vs disjointness

Q: "In a 12-outcome uniform space, |A|=6, |B|=4, |A∩B|=2. Are A and B
independent, disjoint, or dependent?"
```text
<|0|> given: |Ω|=12, |A|=6, |B|=4, |A∩B|=2
<|1|> goal: classify A,B
<|2|> eval: |A∩B|·|Ω|=2·12=24
<|3|> eval: |A|·|B|=6·4=24
<|4|> gate: 24=24 → P(A∩B)=P(A)P(B)
<|5|> check: 2≠0 → not disjoint ✓
<|6|> answer: independent
```
Dependent sample: (12,6,4,3): 36≠24, 3≠0 → `dependent`.

### 53.3 variance as a fraction

Q: "Compute the population variance of {1,3,5}."
```text
<|0|> given: data={1,3,5}, n=3
<|1|> goal: Var
<|2|> eval: mean=(1+3+5)/3=9/3=3
<|3|> eval: deviations: 1−3=−2, 3−3=0, 5−3=2
<|4|> eval: squares: 4+0+4=8
<|5|> rw: Var=8/3
<|6|> check: (−2)+0+2=0 ✓
<|7|> answer: 8/3
```
(The deviation-sum-zero check is a genuine invariant, cheap and varied.)

### 53.4 binomial point probability

Q: "X ~ Bin(4, 1/2). Compute P(X=2)."
```text
<|0|> given: n=4, k=2, p=1/2
<|1|> goal: P(X=2)
<|2|> gate: 0≤2≤4
<|3|> use: binom_pmf: P=C(4,2)·(1/2)^2·(1/2)^2
<|4|> eval: C(4,2)=6
<|5|> eval: (1/2)^4=1/16
<|6|> rw: P=6/16=3/8
<|7|> check: gcd(6,16)=2 ✓
<|8|> answer: 3/8
```
Second: n=5, k=1, p=1/3 → 5·(1/3)·(16/81)=80/243 ✓. Out-of-support lane:
k=7>n=6 → `gate: 7>6 ✗` → answer 0.

### 53.6 CLT standardization

Q: "S is a sum of n=25 iid variables with μ=2, σ²=4. Standardize the observation S=60."
```text
<|0|> given: n=25, μ=2, σ²=4, S=60
<|1|> goal: z=(S−nμ)/√(nσ²)
<|2|> eval: nμ=25·2=50
<|3|> eval: S−nμ=60−50=10
<|4|> eval: nσ²=25·4=100, √100=10
<|5|> rw: z=10/10=1
<|6|> check: 10^2=100 ✓
<|7|> answer: 1
```

## 4. Coverage report (52–53)

- **Missing:** conditional probability chains (P(A|B) from counts),
  expectation linearity (E[aX+b]), total-probability partitions — natural
  53 lanes; limit ALGEBRA (lim of sums/products from given limits) — the
  actual olympiad-adjacent analysis skill, absent; squeeze arguments.
- **Weak realization kept:** 52.5 sup/inf is thin — fine as one substage,
  never as a ledger family.
- **Fold:** 52.6.1 → 52.6.
- 53.5's margin/interval mechanics only earns its slot with the
  containment-verdict lane; otherwise fold into 53.3.

## 5. Cert-oracle notes

Ops `analysis_sequence_limit_witness`, `analysis_monotone_bounded`,
`analysis_epsilon_delta_linear`, `analysis_continuity_classification`,
`analysis_sup_inf_ledger`, `analysis_series_test`,
`analysis_finite_geometric_sum`, `analysis_p_series_threshold`,
`analysis_comparison_series_gate`, `prob_bayes_odds`,
`prob_independence_disjointness`, `prob_variance_population`,
`prob_binomial_support`, `prob_estimator_interval`,
`prob_clt_standardization` (b64-parsing): **ORACLE-UPDATE** to question
recompute; all answers above are exact-rational and independently
recomputable from question text. NEW-OP: `analysis_minimal_witness`
(check both directions: N works AND N−1 fails — that is the minimality
contract and it is finitely checkable); `prob_pmf_exact` (Fraction pmf).
Note the minimality check catches the current generator's dropped-shift
slack — the existing op would certify a non-minimal N, the new one won't.
