# Family 31 — probability_stats.py (stages 31.1–31.15)

## 1. Family map

One builder `_build` dispatched by stage string; single shared skeleton in
`_Stage31Base.generate`.
- File: `src/olympiad_data/generators/probability_stats.py`
- Builder: `_build` (line 177), trace skeleton lines 140–164, specs lines 469–485.
- Stages: 31.1 finite probability, 31.2 union, 31.3 conditional, 31.4 Bayes,
  31.5 independence, 31.6 expectation, 31.7 variance, 31.8 binomial,
  31.9 geometric, 31.10 descriptive stats, 31.11 z-score, 31.12 CI endpoints,
  31.13 hypothesis decision, 31.14 covariance, 31.15 assembly.
- Oracle: `certification/oracles/probability_stats.py` — decodes the
  `check: oracle=probability_stats data=b64:...` blob and independently
  recomputes the answer per family.

## 2. Diagnosis

**The data is not sampled.** `rng` picks only the case branch
(edge/zero/full/boundary/wide/standard) and the question phrasing; each branch
has HARDCODED values (`probability_stats.py:179-466`). Six fixed datasets per
substage → INDEX distinct-answer counts of 4–5 out of 20 samples (31.13: 1,
31.15: 1). The model can memorize the entire stage as six (question → answer)
pairs.

**The trace computes nothing.** All seven non-assembly lines are liturgy; the
answer appears by magic jump from `given:` to `answer:`:

```text
<|0|> given: sample_space=[9,10,11,100]; favorable=[10,100]
<|1|> goal: solve finite sample-space probability
<|2|> signals: exact finite data are exposed for independent recomputation
<|3|> case: finite_probability/boundary
<|4|> legal_transform: probability_stats_exact finite_table declared
<|5|> check: oracle=probability_stats data=b64:eyJhbnN3ZXIiOiIxLzIi...
<|6|> answer: 1/2
```

**Base64 blob in the target channel.** Line `<|5|>` is ~100–200 tokens of
untrainable noise the model must reproduce verbatim — the worst possible SNR.
It also embeds the ANSWER inside the b64 (`"answer":"1/2"`), so the trace
literally contains the answer encoded, twice.

**31.15 answer collapse.** Constant string `probability_stats assembled` for
every sample; a 13-line liturgy with wrapped step tokens (`<|0|> assemble:`
after `<|9|>`), overflowing the 10-token budget.

Prose fraction per triage: signals/legal_transform lines are lane-constant
English on 100% of samples.

## 3. Exemplar traces (new grammar)

All arithmetic machine-verified (50/50 script pass, 2026-07-19).
Values below are *examples of sampled draws* — the rewrite must draw them from
rng ranges, not fixed branches.

### 31.1 finite probability

Q: `Sample space Ω=[1,2,3,4,5,6,7,8]; event A=[2,4,6,8]. Compute P(A).`
```text
<|0|> given: Ω=[1,2,3,4,5,6,7,8]; A=[2,4,6,8]
<|1|> goal: P(A)
<|2|> gate: A⊆Ω ✓
<|3|> eval: |Ω|=8
<|4|> eval: |A|=4
<|5|> rw: P(A)=4/8=1/2
<|6|> check: 0≤1/2≤1 ✓
<|7|> answer: 1/2
```

Q: `Sample space Ω=[3,5,9,11,14]; event A=[5,11]. Compute P(A).`
```text
<|0|> given: Ω=[3,5,9,11,14]; A=[5,11]
<|1|> goal: P(A)
<|2|> gate: A⊆Ω ✓
<|3|> eval: |Ω|=5
<|4|> eval: |A|=2
<|5|> rw: P(A)=2/5
<|6|> check: 0≤2/5≤1 ✓
<|7|> answer: 2/5
```

Reject lane (≤15% weight):

Q: `Sample space Ω=[1,2,3,4,5,6]; event A=[4,7]. Compute P(A).`
```text
<|0|> given: Ω=[1,2,3,4,5,6]; A=[4,7]
<|1|> goal: P(A)
<|2|> gate: 7∈Ω? [1,2,3,4,5,6]∌7 ✗
<|3|> check: 7∉Ω ✓
<|4|> answer: rejected:not_event
```

### 31.2 union

Q: `|Ω|=12, |A|=5, |B|=4, |A∩B|=2. Compute P(A∪B).`
```text
<|0|> given: |Ω|=12, |A|=5, |B|=4, |A∩B|=2
<|1|> goal: P(A∪B)
<|2|> gate: 2≤min(5,4) ✓
<|3|> eval: |A∪B|=5+4−2=7
<|4|> gate: 7≤12 ✓
<|5|> rw: P(A∪B)=7/12
<|6|> check: 7/12≤1 ✓
<|7|> answer: 7/12
```
Variant: `|Ω|=10, |A|=6, |B|=7, |A∩B|=4` → `6+7−4=9` → `9/10`.

### 31.3 conditional (defined + undefined as sampled branches of ONE surface)

Q: `|A∩B|=3, |B|=9. Compute P(A|B).`
```text
<|0|> given: |A∩B|=3, |B|=9
<|1|> goal: P(A|B)
<|2|> gate: |B|=9≠0 → ÷9
<|3|> rw: P(A|B)=3/9=1/3
<|4|> check: 3≤9 ✓
<|5|> answer: 1/3
```
Undefined draw: `gate: |B|=0 ✗ → conditioning undefined` → `answer: undefined`.

### 31.4 Bayes

Q: `Prior weights (A,B)=(2,3); likelihood weights (3,1). Compute P(A|D).`
```text
<|0|> given: prior=(2,3), likelihood=(3,1)
<|1|> goal: P(A∣D)
<|2|> eval: w_A=2×3=6
<|3|> eval: w_B=3×1=3
<|4|> eval: denom=6+3=9
<|5|> gate: 9≠0 → ÷9
<|6|> rw: P(A∣D)=6/9=2/3
<|7|> check: 6/9+3/9=9/9=1 ✓
<|8|> answer: 2/3
```
Variant: prior=(1,4), likelihood=(2,3) → w=(2,12), denom=14 → `1/7`.

### 31.5 independence (eq_iff makes the verdict a checked computation)

Q: `|Ω|=12, |A|=6, |B|=4, |A∩B|=2. Independent?`
```text
<|0|> given: |Ω|=12, |A|=6, |B|=4, |A∩B|=2
<|1|> goal: A⊥B?
<|2|> eval: P(A)P(B)=6/12×4/12=1/6
<|3|> eval: P(A∩B)=2/12=1/6
<|4|> eq_iff: A⊥B ← 1/6=1/6 ✓
<|5|> check: 2≤min(6,4) ✓
<|6|> answer: independent
```
Dependent draw: `|Ω|=10, |A|=5, |B|=4, |A∩B|=3` → `1/2×2/5=1/5` vs `3/10`,
`eq_iff: A⊥B ← 1/5=3/10 ✗` → `answer: dependent`.

### 31.7 variance

Q: `Values [1,2,4]. Compute the population variance.`
```text
<|0|> given: values=[1,2,4]
<|1|> goal: Var
<|2|> eval: μ=(1+2+4)/3=7/3
<|3|> eval: (1−7/3)²=16/9, (2−7/3)²=1/9, (4−7/3)²=25/9
<|4|> eval: Σ=(16+1+25)/9=42/9
<|5|> rw: Var=42/9÷3=14/9
<|6|> check: 14/9≥0 ✓
<|7|> answer: 14/9
```

### 31.8 binomial

Q: `n=5, k=2, p=1/3. Compute P(X=2).`
```text
<|0|> given: n=5, k=2, p=1/3
<|1|> goal: P(X=2)
<|2|> eval: \binom{5}{2}=10
<|3|> eval: (1/3)²=1/9
<|4|> eval: (2/3)³=8/27
<|5|> rw: P=10×1/9×8/27=80/243
<|6|> check: 80≤243 ✓
<|7|> answer: 80/243
```

### 31.9 geometric — Q: `k=3, p=1/4`: `(3/4)²=9/16`, `P=9/16×1/4=9/64`.

### 31.13 hypothesis decision (cross-multiplication kills the verdict jump)

Q: `p-value=1/100, α=1/20. Reject H0?`
```text
<|0|> given: p=1/100, α=1/20
<|1|> goal: p≤α?
<|2|> rw: 1/100≤1/20 ⟺ 1×20≤100×1
<|3|> eval: 20≤100 ✓
<|4|> check: p≤α ✓
<|5|> answer: reject
```
Fail draw: p=3/25, α=1/10 → 3×10=30 vs 25×1=25, 30>25 → `fail_to_reject`.

### 31.14 covariance

Q: `xs=[1,2,3], ys=[2,4,6]. Compute Cov(x,y).`
```text
<|0|> given: xs=[1,2,3], ys=[2,4,6]
<|1|> goal: Cov(x,y)
<|2|> eval: x̄=6/3=2, ȳ=12/3=4
<|3|> eval: (1−2)(2−4)=2, (2−2)(4−4)=0, (3−2)(6−4)=2
<|4|> eval: Σ=2+0+2=4
<|5|> rw: Cov=4/3
<|6|> check: Σ/3=4/3 ✓
<|7|> answer: 4/3
```

Others follow the same shape: 31.6 expectation (weighted sum shown), 31.10
descriptive stats (sort shown, then mean/median/mode/range each on an eval
line), 31.11 z-score (`gate: σ=2≠0` then `(11−7)/2=2`), 31.12 CI
(`[20−3,20+3]=[17,23]`).

## 4. Lane redesign

- **Every substage: replace hardcoded case branches with rng sampling.**
  Case types become *weighted samplers* (edge ≤15%) drawing real values, e.g.
  31.1 samples |Ω|∈[3,12], A a random subset; boundary draws include ∅ and Ω.
- **31.3/31.11 undefined branches**: keep, as sampled gate-failure draws of the
  same question surface (not a separate fixed dataset).
- **31.13**: currently 1 distinct answer; the cross-multiplication trace with
  sampled p, α (both verdicts reachable ~50/50) fixes it.
- **31.15 assembly: answer must become the leaf value.** Fold: sample one of
  the 14 sibling families, run its computation trace, and cite it:
  `fact F1: P(A)=2/5 [31.1]` … `answer: 2/5`. The constant
  `probability_stats assembled` string dies. If a pure-assembly surface is
  wanted, the answer should still be the computed leaf value.
- **b64 payload line dies everywhere.** The oracle recomputes from structured
  data; that data lives in the question surface, not the target channel.

## 5. Coverage report

- POOR: no multi-event chains (P(A∪B∪C)), no complement rule lane, no
  expectation-of-function lane, no Bayes with >2 hypotheses. All are cheap
  extensions of existing lanes.
- 31.10's composite `mean=..;median=..;mode=..;range=..` answer is 4 answers in
  one string; consider splitting into per-query draws (ask for ONE of the four,
  sampled) — smaller answer space per question, more surface variety.
- 31.12 is arithmetic-only (center±margin); teaches nothing beyond stage-2
  addition. Candidate for folding into 31.11 (z-score → interval) or death.
- 31.15 as designed teaches nothing (constant answer, no computation).

## 6. Cert-oracle notes

- `oracles/probability_stats.py` `_extract_payload` greps a step containing
  `probability_stats` + `data=` and b64-decodes it; `_expected_answer`
  recomputes per family and compares to `payload["answer"]` AND
  `problem.answer`. It genuinely recomputes (not FE-style answer echo) — the
  oracle is real; the trace surface is the problem.
- **ORACLE-UPDATE**: with the b64 line gone, extraction must move to parsing
  the `given:` k=v surface (same fields, brace-free rendering already exists in
  `_render_surface`) or to structured problem metadata (preferred: pass the
  data dict through `Problem` metadata rather than the token stream; oracle
  reads metadata, trace stays clean).
- Verdict lanes (31.5/31.13) must keep machine-checkable fields
  (total/a/b/intersection; p_value/alpha) in the question so the oracle's
  consistency guards (`_bounded_count` etc.) still apply.
