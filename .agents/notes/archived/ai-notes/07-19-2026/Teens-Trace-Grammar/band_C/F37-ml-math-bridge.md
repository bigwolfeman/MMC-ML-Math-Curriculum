# Family 37 — ml_math_bridge.py (stages 37.1–37.12)

## 1. Family map

Shared skeleton `_MLMathBase.generate` (ml_math_bridge.py:126-165), 12
builders (168-376), specs 379-392.
- 37.1 softmax, 37.2 cross-entropy, 37.3 entropy, 37.4 KL, 37.5 covariance
  matrix, 37.6 standardization, 37.7 1-D regression, 37.8 LS matrix form,
  37.9 loss gradient, 37.10 L2 regularization, 37.11 confusion metrics,
  37.12 assembly.
- Oracle: `certification/oracles/ml_math.py` — `given: family=` k=v +
  `prove_leaf: answer=` extraction, recomputes.

## 2. Diagnosis

Same dead-`_rng`, hardcoded-per-case skeleton as 32/33/36. Additional
family-specific defects:

**Irrational 12-sig-digit float answers.** 37.1/37.2/37.3/37.4 emit e.g.
`answer: 0.356536244259` (cross-entropy of 0.7). No trace can derive 12
significant digits of a transcendental — the ONLY way the model produces
these tokens is memorizing all ≤6 hardcoded instances. This is
anti-signal by construction, independent of trace quality. Quoting 37.2:

```text
<|0|> given: family=cross_entropy_one_hot; probs=('0', '1', '0'); label=1
<|2|> signals: finite_ml_math_case check=ml_cross_entropy
<|6|> prove_leaf: L_ml ml_cross_entropy answer=-0
<|0|> answer: -0
```
Note also the `-0` artifact (`_flt(-math.log(1.0))` → "-0") — a sign bug
surfacing as a token the grader must treat as distinct from `0`.

**37.12 assembly**: `gradient` component is hardcoded `Fraction(3)`
(ml_math_bridge.py:374) with inputs `gradient_yhat="5/2", gradient_y="1"`
never varying; softmax_sum component is constant `1` by definition (it is
literally the softmax normalization identity) — half the answer string
carries zero bits.

**37.5 covariance matrix**: fixed 3×2 data; biased/n convention hidden;
answer is a 2×2 nested tuple-of-strings.

## 3. Exemplar traces (new grammar)

Design rule for this family: **exact arithmetic only**. Information lanes
use base-2 with dyadic probabilities (log2 of powers of 2 is an integer);
everything else is already rational. Floats die.

### 37.3 entropy (dyadic — exact)

Q: `p=(1/2, 1/4, 1/4). Compute H(p) in bits.`
```text
<|0|> given: p=(1/2, 1/4, 1/4)
<|1|> goal: H(p)
<|2|> gate: 1/2+1/4+1/4=1 ✓
<|3|> eval: −log₂(1/2)=1, −log₂(1/4)=2
<|4|> eval: H=1/2·1+1/4·2+1/4·2
<|5|> rw: H=1/2+1/2+1/2=3/2
<|6|> check: 3/2≤log₂3 ✓
<|7|> answer: 3/2
```
Sampled dyadic distributions: (1/2,1/2)→1; (1/2,1/8,1/8,1/4)→7/4;
degenerate (1,0)→0 with the p=0 term gated out
(`gate: p₂=0 → term=0`).

### 37.2 cross-entropy (power-of-2 probability — exact)

Q: `Model probs p=(1/8, 3/4, 1/8), true label=0. Compute CE in bits.`
```text
<|0|> given: p=(1/8, 3/4, 1/8), label=0
<|1|> goal: −log₂ p₀
<|2|> gate: p₀=1/8>0 ✓
<|3|> rw: 1/8=2⁻³
<|4|> eval: −log₂ 2⁻³=3
<|5|> check: 2⁻³=1/8 ✓
<|6|> answer: 3
```
Reject draw: `gate: p₀=0 ✗` → `answer: rejected:zero_label_probability`.
(Label's probability drawn from {1/2,1/4,1/8,1/16,0}; other entries pad.)

### 37.4 KL divergence (power-of-2 ratios — exact)

Q: `p=(1/2, 1/4, 1/4), q=(1/4, 1/4, 1/2). Compute D(p‖q) in bits.`
```text
<|0|> given: p=(1/2, 1/4, 1/4), q=(1/4, 1/4, 1/2)
<|1|> goal: D(p‖q)
<|2|> gate: qᵢ>0 ∀i ✓
<|3|> eval: log₂(p/q)=(log₂2, log₂1, log₂(1/2))=(1,0,−1)
<|4|> eval: D=1/2·1+1/4·0+1/4·(−1)
<|5|> rw: D=1/2−1/4=1/4
<|6|> check: 1/4≥0 ✓
<|7|> answer: 1/4
```
Sample p, then q as a permutation/reweighting keeping ratios in
{1/4,1/2,1,2,4}. Undefined draw: some qᵢ=0 with pᵢ>0 → gate ✗ →
`rejected:undefined_kl`.

### 37.1 softmax — REDESIGN to the exact sub-skills

True softmax is transcendental; keep the ML semantics, drop the floats.
Two sampled sub-lanes:
1. **argmax+ordering** (what softmax preserves):
   Q: `logits=(2,−1,4). Rank the softmax outputs.`
   `eval: order: 4>2>−1` → `answer: p₂>p₀>p₁` (varied with sample).
2. **exact softmax over log-space logits**: logits are log₂ of powers of two,
   i.e. probs ∝ (2,1,4) (integers): Q: `weights ∝ (2,1,4). Normalize.`
```text
<|0|> given: w=(2,1,4)
<|1|> goal: p=w/Σw
<|2|> eval: Σw=2+1+4=7
<|3|> rw: p=(2/7, 1/7, 4/7)
<|4|> check: 2/7+1/7+4/7=7/7=1 ✓
<|5|> answer: (2/7, 1/7, 4/7)
```

### 37.7 linear regression (already rational — just sample it)

Q: `xs=[1,2,3], ys=[2,3,5]. Fit y=mx+c by least squares.`
```text
<|0|> given: xs=[1,2,3], ys=[2,3,5]
<|1|> goal: slope m, intercept c
<|2|> eval: x̄=6/3=2, ȳ=10/3
<|3|> eval: Σ(x−x̄)(y−ȳ)=(−1)(−4/3)+0+(1)(5/3)=3
<|4|> eval: Σ(x−x̄)²=1+0+1=2
<|5|> gate: 2≠0 → ÷2
<|6|> rw: m=3/2, c=10/3−(3/2)·2=1/3
<|7|> check: m·2+c=10/3=ȳ ✓
<|8|> answer: slope=3/2,intercept=1/3
```
Degenerate draw: all xs equal → `gate: Σ(x−x̄)²=0 ✗` →
`rejected:denominator_zero`.

### 37.9 loss gradient

Q: `ŷ=5/2, y=1, loss=(ŷ−y)². Compute ∂loss/∂ŷ.`
```text
<|0|> given: ŷ=5/2, y=1, L=(ŷ−y)²
<|1|> goal: ∂L/∂ŷ
<|2|> rw: ∂L/∂ŷ=2(ŷ−y)
<|3|> eval: ŷ−y=5/2−1=3/2
<|4|> eval: 2·3/2=3
<|5|> check: 2(3/2)=3 ✓
<|6|> answer: 3
```

### 37.11 confusion metrics

Q: `tp=3, fp=1, tn=4, fn=2. Compute accuracy, precision, recall, F1.`
```text
<|0|> given: tp=3, fp=1, tn=4, fn=2
<|1|> goal: acc, prec, rec, F1
<|2|> gate: tp+fp=4≠0, tp+fn=5≠0 ✓
<|3|> eval: acc=(3+4)/10=7/10
<|4|> eval: prec=3/4, rec=3/5
<|5|> eval: F1=2·3/(6+1+2)=6/9=2/3
<|6|> check: 2/3 between 3/5 and 3/4 ✓
<|7|> answer: acc=7/10,prec=3/4,rec=3/5,f1=2/3
```
The F1-between-prec-and-rec check is a real invariant (harmonic mean).

## 4. Lane redesign

- **Floats die family-wide**; dyadic/log₂ reformulation for 37.1–37.4 as
  above. This keeps the ML vocabulary (softmax/CE/entropy/KL) while making
  every answer derivable — the entire point of a bridge stage.
- **37.6/37.10/37.5/37.8**: already exact — sample the vectors/matrices
  (37.8 shares the F32-33 least-squares trace shape; keep surfaces
  consistent), show the mean-centering and the ÷n choice explicitly
  (`rw: Cov=Σ(x−x̄)(y−ȳ)ᵀ/3` — n vs n−1 stated in the question).
- **37.12 assembly**: constant components die. Citation form: normalize
  sampled weights (F1), CE of the sampled label under F1's p (F2), answer =
  the CE value. All parts sampled, all exact.
- Verdict/reject draws (zero denominators, zero label prob, σ=0) stay as
  ≤15% weighted branches of the same question surfaces.

## 5. Coverage report

- POOR: no gradient-descent-step lane (w←w−η∇L with rational η — one eval
  line, high ML value); no dot-product-attention-shaped lane (softmax(qk)v
  with the exact ∝-weights trick above makes this feasible); no bias-variance
  or train/test split concept — all fine to skip at this stage but note the
  gap for the ML-bridge ambition.
- 37.5 covariance MATRIX duplicates 31.14 covariance scalar — align: 31.14
  teaches the scalar; 37.5 should sample 2 features and reuse the scalar as
  a cited fact per entry, not recompute silently.
- 37.9 is a one-liner after stage 5 algebra; it earns its slot only as the
  chain-rule anchor — extend to `L=(wx−y)²`, `∂L/∂w=2(wx−y)·x` (one more
  eval line, real chain rule, connects to missing 36.4 chain coverage).

## 6. Cert-oracle notes

- `oracles/ml_math.py` — same parse pattern (`given: family=` +
  `prove_leaf: answer=`), recomputes including float paths with `_flt`
  formatting. ORACLE-UPDATE:
  1. answer source → `problem.answer` (prove_leaf dies).
  2. float recomputation branches (softmax/entropy/CE/KL) must be replaced
     by the exact dyadic recomputation — NEW-OP for the log₂ forms
     (`entropy_dyadic`, `ce_pow2`, `kl_pow2_ratios`, `normalize_weights`).
  3. `-0` normalization bug disappears with the floats; do not port `_flt`.
- 37.11's between-check and 37.7's mean-point check are oracle-verifiable
  invariants — add them as refutation checks (right answer with fabricated
  intermediate lines should refute).
