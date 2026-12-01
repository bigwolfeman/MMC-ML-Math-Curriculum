# Trace family: ml_math_bridge (band 37: softmax normalization, cross-entropy, entropy, KL divergence, covariance, centering, linear regression, least squares, loss gradients, L2 regularization, confusion metrics)

Status: written to [STYLE.md](../STYLE.md) v3.0 (2026-10-16, W-LA33); the `lint_records.py` result is in §8.

Spec: [Spec 02](../../../02-track-b-curriculum-and-rl.md). Contract: [STYLE.md](../STYLE.md). Author: W-LA33 (Spec 03 stage building, T-703). Date: 2026-10-16. Measured at `4a2e379` (working tree), SmolLM2-135M tokenizer, seeds 1-400, difficulty 1.0.

Op lanes: migrated

Every lane block of this file is an op lane (STYLE v3.0 §8.5). The Lean ops
are in `ops/lean_linalg.py` and the Python ops in `ops/linalg.py` (both
W-LA33). Each op computes the value from the question's numbers and refuses
a guess that is not that value. A Lean op refuses an instance its statement
does not describe (`op_arg_type`: a distribution that does not sum to 1, a
probability that is not a power of 2, a design with one x value).

**Result.** 24 lanes. 19 `record` (12 Lean, 7 Python), 0 `beside`, 5 `none`.
The admission numbers are in the W-LA33 gate file (N4).

## 1. Substages covered

| id | name | generator | tool | what the record states or prints |
|---|---|---|---|---|
| 37.1 | logits and softmax | `stage37_softmax_37_1` (`Stage37SoftmaxGenerator`) | Python | w / Σw as exact rationals |
| 37.2 | cross-entropy | `stage37_cross_entropy_37_2` | Lean | `-Real.logb 2 (p label) = ?1` |
| 37.3 | entropy | `stage37_entropy_37_3` | Lean | `-∑ i, p i * Real.logb 2 (p i) = ?1` |
| 37.4 | KL divergence | `stage37_kl_divergence_37_4` | Lean | `∑ i, p i * Real.logb 2 (p i / q i) = ?1` |
| 37.5 | covariance matrix | `stage37_covariance_matrix_37_5` | Lean | `(1 / n) • ∑ k, Matrix.vecMulVec (x k − μ) (x k − μ)` |
| 37.6 | centering | `stage37_standardization_37_6` | Python | values − mean |
| 37.7 | linear regression | `stage37_linear_regression_37_7` | Lean | the line (m, c) whose squared error is at most that of every line |
| 37.8 | least squares, matrix form | `stage37_least_squares_matrix_37_8` | Lean | the normal equation, as 33.9 |
| 37.9 | loss gradients | `stage37_loss_gradient_37_9` | Lean | `deriv (fun w : ℝ => (w * x − y) ^ 2) w₀` |
| 37.10 | L2 regularization | `stage37_regularization_37_10` | Python | λ‖w‖² and 2λw |
| 37.11 | confusion metrics | `stage37_confusion_metrics_37_11` | Python | accuracy, precision, recall, F1 |
| 37.12 | assembly | `stage37_ml_assembly_37_12` | Python | p = w / Σw and −log₂ p_label |

```coverage
stages: 37.1 37.2 37.3 37.4 37.5 37.6 37.7 37.8 37.9 37.10 37.11 37.12
stage | lane | tool | status | note
37.1 | stage37_softmax | python | record | excluded: the `Compute this logits and Softmax. Values:` frame names softmax, and the answer is the linear normalization w / Σw, not a softmax (33/325); 208 answers, 230 instances, modal 5%
37.1 | stage37_softmax_edge | python | record | excluded: as stage37_softmax (6/75); 66 answers, 66 instances, modal 3%
37.2 | stage37_cross_entropy | lean | record | excluded: the `Compute this cross Entropy. Values:` frame, which states no log base (48/325); 6 answers, 266 instances, modal `3` 32%
37.2 | stage37_cross_entropy_edge | lean | none | the label probability is 0 on 75/75 draws and the DSL answer is the label `rejected:zero_label_probability`, which no template states (§4)
37.3 | stage37_entropy | lean | record | excluded: the `Compute this entropy. Values:` frame, which states no log base (34/325); 4 answers, 8 instances, modal 35% (§5)
37.3 | stage37_entropy_edge | lean | record | excluded: as stage37_entropy (6/75); 4 answers, 8 instances, modal 36% (§5)
37.4 | stage37_kl_divergence | lean | record | excluded: the `Compute this kL Divergence. Values:` frame, which states no log base or order (38/325); 20 answers, 151 instances, modal 33%; over 512: on the 6-entry draws; Mathlib's `norm_num` does not evaluate `Real.logb`, so each distinct ratio pᵢ/qᵢ is rewritten once as a power of 2 and read by two lemmas (log₂ 2ᵏ = k, log₂ (2ᵏ)⁻¹ = −k), and the statement writes both distributions
37.4 | stage37_kl_divergence_edge | lean | none | q is 0 where p is not on 75/75 draws and the DSL answer is the label `rejected:undefined_kl`, which no template states (§4)
37.5 | stage37_covariance_matrix | lean | record | excluded: the `Compute this covariance Matrix. Values:` frame, which states no divisor (31/325); 287 answers, 294 instances, modal 1%
37.5 | stage37_covariance_matrix_edge | lean | record | excluded: as stage37_covariance_matrix (7/75); 68 answers, 68 instances, modal 1%
37.6 | stage37_standardization | python | record | excluded: the `Compute this correlation and Standardization. Values:` frame, which asks for no centering (54/325); 253 answers, 270 instances, modal 1%
37.6 | stage37_standardization_edge | python | none | the DSL answer is `rejected:sigma_zero` on 75/75 draws, but the question asks to center the values, which needs no σ: the answer is wrong for the question (§4)
37.7 | stage37_linear_regression | lean | record | 321 answers, 325 instances, modal 1%
37.7 | stage37_linear_regression_edge | lean | none | every x is equal on 75/75 draws, so no line is the least-squares fit, and the DSL answer is the label `rejected:denominator_zero`, which no template states (§4)
37.8 | stage37_least_squares_matrix | lean | record | 246 answers, 324 instances, modal 2%
37.8 | stage37_least_squares_matrix_edge | lean | record | 67 answers, 75 instances, modal 4%
37.9 | stage37_loss_gradient | lean | record | excluded: the `Compute this simple Loss Gradients. Values:` frame, which does not say which derivative (32/325); 87 answers, 200 instances, modal 4%
37.9 | stage37_loss_gradient_edge | lean | record | excluded: as stage37_loss_gradient (4/75); 43 answers, 65 instances, modal 7%
37.10 | stage37_regularization | python | record | excluded: the `Compute this regularization. Values:` frame, which asks for neither the penalty nor the gradient (32/325); 272 answers, 272 instances, modal 1%
37.10 | stage37_regularization_edge | python | record | excluded: as stage37_regularization (6/75); 68 answers, 68 instances, modal 3%
37.11 | stage37_confusion_metrics | python | record | excluded: the `Compute this confusion Matrix Metrics. Values:` frame, which names no metric (33/325); 289 answers, 290 instances, modal 1%
37.11 | stage37_confusion_metrics_edge | python | none | a metric's denominator is 0 on 75/75 draws (6 instances) and the DSL answer is the label `rejected:metric_denominator_zero`, which no template states (§4)
37.12 | stage37_ml_assembly | python | record | excluded: the `Compute this mL Math Assembly. Values:` frame, which asks for nothing (37/325); 51 answers, 80 instances, modal 12%
37.12 | stage37_ml_assembly_edge | python | record | excluded: as stage37_ml_assembly (6/75); 33 answers, 46 instances, modal 7%
```

## 2. Tool

The Lean lanes pass the probe of STYLE §6.1: `Real.logb 2` states bits,
`Matrix.vecMulVec` states the outer products of the covariance, `deriv`
states the gradient, and 37.7 states the least-squares line as the line whose
squared error is at most that of every line (the question's property, not the
normal equations' arithmetic). Uniqueness for 37.7 comes from comparing the
two minimizers: each one's error is at most the other's, so the squares of
the differences are 0.

Five template groups are Python:

- 37.1, 37.6, 37.10 and 37.12 answer with a vector whose length changes from
  draw to draw (2-4, 3-4, 2-3 and 3-5 entries). A lane block has one
  `hole-type:`, and a vector's Lean type carries its length (`Fin 3 → ℚ`), so
  one Lean block cannot state every draw; a template group shares one tool
  set (L53).
- 37.11 asks for four ratios of four counts. Mathlib has no confusion-matrix
  notion, so a Lean statement would be the arithmetic `(tp + tn) / (tp + fp +
  tn + fn) = ?1 ∧ …`, a shadow of the question (§6.1). Probe O1 kernel-checked
  `(1 + 5 : ℚ) / (1 + 1 + 5 + 1) = 3 / 4 ∧ …`, which is why it is rejected:
  it checks, and it teaches nothing a Python print does not.

The Python ops teach `sympy.Rational`, `sympy.Integer`, `sympy.Matrix`,
`Matrix.dot` and `sympy.log`, with two or three program shapes each.

## 3. Tool records

**37.1.** The weights over their sum, in the question's order.

Largest admitted record of seeds 1-400: seed 12, 98 tokens

```lane
stage: 37.1
lane: stage37_softmax stage37_softmax_edge
tool: python
kind: value
type: tuple
op: normalize_weights(d1)
exclude: search('^Compute this logits', q)
```

```record
stage: 37.1
lane: stage37_softmax
seed: 2
source: sampler
tool: python
kind: value
tokens: 76
---
Task (logits and Softmax): Normalize the weights to a probability vector p. Setup: w=(2,2).
<|tool|>python
import sympy
w = (2, 2)
print([sympy.Integer(x) / sum(w) for x in w])
<|/tool|>
<|A|>(1/2,1/2)<|/A|><|endoftext|>
```
```record
stage: 37.1
lane: stage37_softmax
seed: 12
source: sampler
tool: python
kind: value
tokens: 98
---
Task (logits and Softmax): Normalize the weights to a probability vector p. Setup: w=(6,3,7,1).
<|tool|>python
import sympy
w = (6, 3, 7, 1)
print([sympy.Rational(x, sum(w)) for x in w])
<|/tool|>
<|A|>(6/17,3/17,7/17,1/17)<|/A|><|endoftext|>
```
```record
stage: 37.1
lane: stage37_softmax_edge
seed: 1
source: sampler
tool: python
kind: value
tokens: 73
---
Compute exactly. Normalize the weights to a probability vector p. Inputs: w=(5,2).
<|tool|>python
import sympy
w = (5, 2)
print([sympy.Rational(x, sum(w)) for x in w])
<|/tool|>
<|A|>(5/7,2/7)<|/A|><|endoftext|>
```
```record
stage: 37.1
lane: stage37_softmax_edge
seed: 139
source: sampler
tool: python
kind: value
tokens: 98
---
Task (logits and Softmax): Normalize the weights to a probability vector p. Setup: w=(5,1,6,5).
<|tool|>python
import sympy
w = (5, 1, 6, 5)
print([sympy.Integer(x) / sum(w) for x in w])
<|/tool|>
<|A|>(5/17,1/17,6/17,5/17)<|/A|><|endoftext|>
```

**37.2.** The label is the last number of the question; p has 5 to 9 entries,
each two numbers, so one op line per count of numbers reads the label.

Largest admitted record of seeds 1-400: seed 226, 259 tokens

```lane
stage: 37.2
lane: stage37_cross_entropy
tool: lean
kind: value
type: int
hole-type: ℝ
op: len(n) == 11 => cross_entropy_bits(d1, n11)
op: len(n) == 13 => cross_entropy_bits(d1, n13)
op: len(n) == 15 => cross_entropy_bits(d1, n15)
op: len(n) == 17 => cross_entropy_bits(d1, n17)
op: len(n) == 19 => cross_entropy_bits(d1, n19)
exclude: search('^Compute this cross', q)
```

```record
stage: 37.2
lane: stage37_cross_entropy
seed: 2
source: sampler
tool: lean
kind: value
tokens: 204
---
Compute the cross-entropy −log₂ of the label probability. Data: p=(1/16,1/4,1/8,1/2,1/16), label=4.
<|tool|>lean
import Mathlib
theorem t : -Real.logb 2 ((![1 / 16, 1 / 4, 1 / 8, 1 / 2, 1 / 16] : Fin 5 → ℝ) 4) = 4 := by
  show -Real.logb 2 (1 / 16) = 4
  rw [show (1 / 16 : ℝ) = (2 ^ 4)⁻¹ by norm_num, Real.logb_inv, Real.logb_pow, Real.logb_self_eq_one one_lt_two]
  norm_num
<|/tool|>
<|A|>4<|/A|><|endoftext|>
```
```record
stage: 37.2
lane: stage37_cross_entropy
seed: 226
source: sampler
tool: lean
kind: value
tokens: 259
---
Compute the cross-entropy −log₂ of the label probability. Use the stated data: p=(1/64,1/64,1/16,1/2,1/4,1/64,1/128,1/128,1/8), label=5.
<|tool|>lean
import Mathlib
theorem t : -Real.logb 2 ((![1 / 64, 1 / 64, 1 / 16, 1 / 2, 1 / 4, 1 / 64, 1 / 128, 1 / 128, 1 / 8] : Fin 9 → ℝ) 5) = 6 := by
  show -Real.logb 2 (1 / 64) = 6
  rw [show (1 / 64 : ℝ) = (2 ^ 6)⁻¹ by norm_num, Real.logb_inv, Real.logb_pow, Real.logb_self_eq_one one_lt_two]
  norm_num
<|/tool|>
<|A|>6<|/A|><|endoftext|>
```

**37.3.** Each distinct probability gets its `Real.logb 2` lemma, then the sum
is expanded and evaluated.

Largest admitted record of seeds 1-400: seed 14, 392 tokens

```lane
stage: 37.3
lane: stage37_entropy stage37_entropy_edge
tool: lean
kind: value
type: rational
hole-type: ℝ
op: entropy_bits(d1)
exclude: search('^Compute this entropy', q)
```

```record
stage: 37.3
lane: stage37_entropy
seed: 2
source: sampler
tool: lean
kind: value
tokens: 312
---
Entropy. Compute the entropy H(p) in bits. Given p=(1/2,1/2).
<|tool|>lean
import Mathlib
theorem t (p : Fin 2 → ℝ) (h1 : p = ![1 / 2, 1 / 2]) : -∑ i, p i * Real.logb 2 (p i) = 1 := by
  subst h1
  have h2 : ∀ k : ℕ, Real.logb 2 (2 ^ k) = k := fun (k : ℕ) => by
    rw [Real.logb_pow, Real.logb_self_eq_one one_lt_two, mul_one]
  have h3 : ∀ k : ℕ, Real.logb 2 ((2 ^ k)⁻¹) = -k := fun (k : ℕ) => by
    rw [Real.logb_inv, h2]
  simp only [Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.cons_val_zero, Matrix.cons_val_succ, add_zero]
  rw [show (1 / 2 : ℝ) = (2 ^ 1)⁻¹ by norm_num]
  simp only [h3]
  norm_num
<|/tool|>
<|A|>1<|/A|><|endoftext|>
```
```record
stage: 37.3
lane: stage37_entropy
seed: 51
source: sampler
tool: lean
kind: value
tokens: 392
---
Work the exact case. Compute the entropy H(p) in bits. Data: p=(1/8,1/8,1/4,1/2).
<|tool|>lean
import Mathlib
theorem t (p : Fin 4 → ℝ) (h1 : p = ![1 / 8, 1 / 8, 1 / 4, 1 / 2]) : -∑ i, p i * Real.logb 2 (p i) = 7 / 4 := by
  subst h1
  have h2 : ∀ k : ℕ, Real.logb 2 (2 ^ k) = k := fun (k : ℕ) => by
    rw [Real.logb_pow, Real.logb_self_eq_one one_lt_two, mul_one]
  have h3 : ∀ k : ℕ, Real.logb 2 ((2 ^ k)⁻¹) = -k := fun (k : ℕ) => by
    rw [Real.logb_inv, h2]
  simp only [Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.cons_val_zero, Matrix.cons_val_succ, add_zero]
  rw [show (1 / 8 : ℝ) = (2 ^ 3)⁻¹ by norm_num, show (1 / 4 : ℝ) = (2 ^ 2)⁻¹ by norm_num, show (1 / 2 : ℝ) = (2 ^ 1)⁻¹ by norm_num]
  simp only [h3]
  norm_num
<|/tool|>
<|A|>7/4<|/A|><|endoftext|>
```
```record
stage: 37.3
lane: stage37_entropy_edge
seed: 1
source: sampler
tool: lean
kind: value
tokens: 312
---
Entropy. Compute the entropy H(p) in bits. Given p=(1/2,1/2).
<|tool|>lean
import Mathlib
theorem t (p : Fin 2 → ℝ) (h1 : p = ![1 / 2, 1 / 2]) : -∑ i, p i * Real.logb 2 (p i) = 1 := by
  subst h1
  have h2 : ∀ k : ℕ, Real.logb 2 (2 ^ k) = k := fun (k : ℕ) => by
    rw [Real.logb_pow, Real.logb_self_eq_one one_lt_two, mul_one]
  have h3 : ∀ k : ℕ, Real.logb 2 ((2 ^ k)⁻¹) = -k := fun (k : ℕ) => by
    rw [Real.logb_inv, h2]
  simp only [Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.cons_val_zero, Matrix.cons_val_succ, add_zero]
  rw [show (1 / 2 : ℝ) = (2 ^ 1)⁻¹ by norm_num]
  simp only [h3]
  norm_num
<|/tool|>
<|A|>1<|/A|><|endoftext|>
```
```record
stage: 37.3
lane: stage37_entropy_edge
seed: 14
source: sampler
tool: lean
kind: value
tokens: 392
---
Work the exact case. Compute the entropy H(p) in bits. Data: p=(1/2,1/4,1/8,1/8).
<|tool|>lean
import Mathlib
theorem t (p : Fin 4 → ℝ) (h1 : p = ![1 / 2, 1 / 4, 1 / 8, 1 / 8]) : -∑ i, p i * Real.logb 2 (p i) = 7 / 4 := by
  subst h1
  have h2 : ∀ k : ℕ, Real.logb 2 (2 ^ k) = k := fun (k : ℕ) => by
    rw [Real.logb_pow, Real.logb_self_eq_one one_lt_two, mul_one]
  have h3 : ∀ k : ℕ, Real.logb 2 ((2 ^ k)⁻¹) = -k := fun (k : ℕ) => by
    rw [Real.logb_inv, h2]
  simp only [Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.cons_val_zero, Matrix.cons_val_succ, add_zero]
  rw [show (1 / 2 : ℝ) = (2 ^ 1)⁻¹ by norm_num, show (1 / 4 : ℝ) = (2 ^ 2)⁻¹ by norm_num, show (1 / 8 : ℝ) = (2 ^ 3)⁻¹ by norm_num]
  simp only [h3]
  norm_num
<|/tool|>
<|A|>7/4<|/A|><|endoftext|>
```

**37.4.** As 37.3, one lemma per distinct ratio p_i / q_i.

Largest admitted record of seeds 1-400: seed 355, 624 tokens

```lane
stage: 37.4
lane: stage37_kl_divergence
tool: lean
kind: value
type: rational
hole-type: ℝ
op: kl_divergence_bits(d1, d2)
exclude: search('^Compute this kL', q)
```

```record
stage: 37.4
lane: stage37_kl_divergence
seed: 2
source: sampler
tool: lean
kind: value
tokens: 348
---
Work the exact case. Compute the KL divergence D(p‖q) in bits. Data: p=(1/4,1/4,1/2), q=(1/4,1/4,1/2).
<|tool|>lean
import Mathlib
theorem t (p : Fin 3 → ℝ) (h1 : p = ![1 / 4, 1 / 4, 1 / 2]) : ∑ i, p i * Real.logb 2 (p i / (![1 / 4, 1 / 4, 1 / 2] : Fin 3 → ℝ) i) = 0 := by
  subst h1
  have h2 : ∀ k : ℕ, Real.logb 2 (2 ^ k) = k := fun (k : ℕ) => by
    rw [Real.logb_pow, Real.logb_self_eq_one one_lt_two, mul_one]
  simp only [Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.cons_val_zero, Matrix.cons_val_succ, add_zero]
  rw [show (1 / 4 / (1 / 4) : ℝ) = 2 ^ 0 by norm_num, show (1 / 2 / (1 / 2) : ℝ) = 2 ^ 0 by norm_num]
  simp only [h2]
  norm_num
<|/tool|>
<|A|>0<|/A|><|endoftext|>
```
```record
stage: 37.4
lane: stage37_kl_divergence
seed: 355
source: sampler
tool: lean
kind: value
tokens: 624
---
Task (kL Divergence): Compute the KL divergence D(p‖q) in bits. Setup: p=(1/16,1/32,1/32,1/8,1/4,1/2), q=(1/2,1/4,1/8,1/16,1/32,1/32).
<|tool|>lean
import Mathlib
theorem t (p : Fin 6 → ℝ) (h1 : p = ![1 / 16, 1 / 32, 1 / 32, 1 / 8, 1 / 4, 1 / 2]) : ∑ i, p i * Real.logb 2 (p i / (![1 / 2, 1 / 4, 1 / 8, 1 / 16, 1 / 32, 1 / 32] : Fin 6 → ℝ) i) = 81 / 32 := by
  subst h1
  have h2 : ∀ k : ℕ, Real.logb 2 (2 ^ k) = k := fun (k : ℕ) => by
    rw [Real.logb_pow, Real.logb_self_eq_one one_lt_two, mul_one]
  have h3 : ∀ k : ℕ, Real.logb 2 ((2 ^ k)⁻¹) = -k := fun (k : ℕ) => by
    rw [Real.logb_inv, h2]
  simp only [Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.cons_val_zero, Matrix.cons_val_succ, add_zero]
  rw [show (1 / 16 / (1 / 2) : ℝ) = (2 ^ 3)⁻¹ by norm_num, show (1 / 32 / (1 / 4) : ℝ) = (2 ^ 3)⁻¹ by norm_num, show (1 / 32 / (1 / 8) : ℝ) = (2 ^ 2)⁻¹ by norm_num, show (1 / 8 / (1 / 16) : ℝ) = 2 ^ 1 by norm_num, show (1 / 4 / (1 / 32) : ℝ) = 2 ^ 3 by norm_num, show (1 / 2 / (1 / 32) : ℝ) = 2 ^ 4 by norm_num]
  simp only [h2, h3]
  norm_num
<|/tool|>
<|A|>81/32<|/A|><|endoftext|>
```

**37.5.** The rows of `data` are the samples; the divisor is the question's n
(3 on every draw), and μ is a binder because the statement reads it twice.

Largest admitted record of seeds 1-400: seed 200, 284 tokens

```lane
stage: 37.5
lane: stage37_covariance_matrix stage37_covariance_matrix_edge
tool: lean
kind: value
type: matrix
hole-type: Matrix (Fin 2) (Fin 2) ℚ
op: covariance_matrix(d1, n9)
exclude: search('^Compute this covariance', q)
```

```record
stage: 37.5
lane: stage37_covariance_matrix
seed: 3
source: sampler
tool: lean
kind: value
tokens: 257
---
Covariance Matrix. Compute the 2×2 covariance matrix (÷n). Given data=[[3,−3],[0,4],[2,5]], n=3.
<|tool|>lean
import Mathlib
theorem t (data : Matrix (Fin 3) (Fin 2) ℚ) (μ : Fin 2 → ℚ) (h1 : data = !![3, -3; 0, 4; 2, 5]) (h2 : μ = (1 / 3 : ℚ) • ∑ k, data k) : (1 / 3 : ℚ) • ∑ k, Matrix.vecMulVec (data k - μ) (data k - μ) = !![14 / 9, -3; -3, 38 / 3] := by
  subst h1 h2
  ext i j
  fin_cases i <;> fin_cases j <;> simp [Fin.sum_univ_three, Matrix.vecMulVec] <;> norm_num
<|/tool|>
<|A|>[[14/9,−3],[−3,38/3]]<|/A|><|endoftext|>
```
```record
stage: 37.5
lane: stage37_covariance_matrix
seed: 17
source: sampler
tool: lean
kind: value
tokens: 283
---
Work the exact case. Compute the 2×2 covariance matrix (÷n). Data: data=[[7,−1],[0,−1],[−3,7]], n=3.
<|tool|>lean
import Mathlib
theorem t (data : Matrix (Fin 3) (Fin 2) ℚ) (μ : Fin 2 → ℚ) (h1 : data = !![7, -1; 0, -1; -3, 7]) (h2 : μ = (1 / 3 : ℚ) • ∑ k, data k) : (1 / 3 : ℚ) • ∑ k, Matrix.vecMulVec (data k - μ) (data k - μ) = !![158 / 9, -104 / 9; -104 / 9, 128 / 9] := by
  subst h1 h2
  ext i j
  fin_cases i <;> fin_cases j <;> simp [Fin.sum_univ_three, Matrix.vecMulVec] <;> norm_num
<|/tool|>
<|A|>[[158/9,−104/9],[−104/9,128/9]]<|/A|><|endoftext|>
```
```record
stage: 37.5
lane: stage37_covariance_matrix_edge
seed: 1
source: sampler
tool: lean
kind: value
tokens: 280
---
Compute exactly. Compute the 2×2 covariance matrix (÷n). Inputs: data=[[8,7],[7,−4],[−1,−4]], n=3.
<|tool|>lean
import Mathlib
theorem t (data : Matrix (Fin 3) (Fin 2) ℚ) (μ : Fin 2 → ℚ) (h1 : data = !![8, 7; 7, -4; -1, -4]) (h2 : μ = (1 / 3 : ℚ) • ∑ k, data k) : (1 / 3 : ℚ) • ∑ k, Matrix.vecMulVec (data k - μ) (data k - μ) = !![146 / 9, 110 / 9; 110 / 9, 242 / 9] := by
  subst h1 h2
  ext i j
  fin_cases i <;> fin_cases j <;> simp [Fin.sum_univ_three, Matrix.vecMulVec] <;> norm_num
<|/tool|>
<|A|>[[146/9,110/9],[110/9,242/9]]<|/A|><|endoftext|>
```
```record
stage: 37.5
lane: stage37_covariance_matrix_edge
seed: 200
source: sampler
tool: lean
kind: value
tokens: 284
---
Work the exact case. Compute the 2×2 covariance matrix (÷n). Data: data=[[−2,6],[6,−5],[−3,4]], n=3.
<|tool|>lean
import Mathlib
theorem t (data : Matrix (Fin 3) (Fin 2) ℚ) (μ : Fin 2 → ℚ) (h1 : data = !![-2, 6; 6, -5; -3, 4]) (h2 : μ = (1 / 3 : ℚ) • ∑ k, data k) : (1 / 3 : ℚ) • ∑ k, Matrix.vecMulVec (data k - μ) (data k - μ) = !![146 / 9, -167 / 9; -167 / 9, 206 / 9] := by
  subst h1 h2
  ext i j
  fin_cases i <;> fin_cases j <;> simp [Fin.sum_univ_three, Matrix.vecMulVec] <;> norm_num
<|/tool|>
<|A|>[[146/9,−167/9],[−167/9,206/9]]<|/A|><|endoftext|>
```

**37.6.** Each value minus the mean, exact.

Largest admitted record of seeds 1-400: seed 9, 109 tokens

```lane
stage: 37.6
lane: stage37_standardization
tool: python
kind: value
type: list
op: center_values(d1)
exclude: search('^Compute this correlation', q)
```

```record
stage: 37.6
lane: stage37_standardization
seed: 3
source: sampler
tool: python
kind: value
tokens: 85
---
Center the values (subtract the mean). Data: values=[5,9,−4].
<|tool|>python
import sympy
values = [5, 9, -4]
print([x - sympy.Rational(sum(values), len(values)) for x in values])
<|/tool|>
<|A|>[5/3,17/3,−22/3]<|/A|><|endoftext|>
```
```record
stage: 37.6
lane: stage37_standardization
seed: 9
source: sampler
tool: python
kind: value
tokens: 109
---
Task (correlation and Standardization): Center the values (subtract the mean). Setup: values=[2,−2,−1,−6].
<|tool|>python
import sympy
values = [2, -2, -1, -6]
print([sympy.Rational(len(values) * x - sum(values), len(values)) for x in values])
<|/tool|>
<|A|>[15/4,−1/4,3/4,−17/4]<|/A|><|endoftext|>
```

**37.7.** xs and ys have 3 or 4 entries, so n is the 7th or the 9th number.

Largest admitted record of seeds 1-400: seed 354, 403 tokens

```lane
stage: 37.7
lane: stage37_linear_regression
tool: lean
kind: value
type: record
read: slope=$0,intercept=$1 => ($0, $1)
hole-type: ℚ ; ℚ
op: len(n) == 7 => least_squares_line(d1, d2, n7)
op: len(n) == 9 => least_squares_line(d1, d2, n9)
```

```record
stage: 37.7
lane: stage37_linear_regression
seed: 2
source: sampler
tool: lean
kind: value
tokens: 384
---
Fit y=mx+c by least squares. Data: xs=[−2,0,1,6], ys=[−1,4,−2,4], n=4.
<|tool|>lean
import Mathlib
theorem t (xs ys : Fin 4 → ℚ) (h1 : xs = ![-2, 0, 1, 6]) (h2 : ys = ![-1, 4, -2, 4]) : ∀ m c : ℚ, ∑ i, (ys i - (71 / 139 * xs i + 85 / 139)) ^ 2 ≤ ∑ i, (ys i - (m * xs i + c)) ^ 2 := by
  subst h1 h2
  intro m c
  simp only [Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.cons_val_zero, Matrix.cons_val_succ, add_zero]
  nlinarith [sq_nonneg ((m - (71 / 139)) * (-2) + (c - (85 / 139))), sq_nonneg ((m - (71 / 139)) * 0 + (c - (85 / 139))), sq_nonneg ((m - (71 / 139)) * 1 + (c - (85 / 139))), sq_nonneg ((m - (71 / 139)) * 6 + (c - (85 / 139)))]
<|/tool|>
<|A|>slope=71/139,intercept=85/139<|/A|><|endoftext|>
```
```record
stage: 37.7
lane: stage37_linear_regression
seed: 354
source: sampler
tool: lean
kind: value
tokens: 403
---
Fit y=mx+c by least squares. Use the stated data: xs=[−4,−3,−2,6], ys=[−1,−2,5,5], n=4.
<|tool|>lean
import Mathlib
theorem t (xs ys : Fin 4 → ℚ) (h1 : xs = ![-4, -3, -2, 6]) (h2 : ys = ![-1, -2, 5, 5]) : ∀ m c : ℚ, ∑ i, (ys i - (141 / 251 * xs i + 545 / 251)) ^ 2 ≤ ∑ i, (ys i - (m * xs i + c)) ^ 2 := by
  subst h1 h2
  intro m c
  simp only [Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.cons_val_zero, Matrix.cons_val_succ, add_zero]
  nlinarith [sq_nonneg ((m - (141 / 251)) * (-4) + (c - (545 / 251))), sq_nonneg ((m - (141 / 251)) * (-3) + (c - (545 / 251))), sq_nonneg ((m - (141 / 251)) * (-2) + (c - (545 / 251))), sq_nonneg ((m - (141 / 251)) * 6 + (c - (545 / 251)))]
<|/tool|>
<|A|>slope=141/251,intercept=545/251<|/A|><|endoftext|>
```

**37.8.** The op of 33.9.

Largest admitted record of seeds 1-400: seed 313, 247 tokens

```lane
stage: 37.8
lane: stage37_least_squares_matrix stage37_least_squares_matrix_edge
tool: lean
kind: value
type: rational
hole-type: ℚ
op: normal_equation_solution(d1, d2)
```

```record
stage: 37.8
lane: stage37_least_squares_matrix
seed: 2
source: sampler
tool: lean
kind: value
tokens: 237
---
Work the exact case. Solve the least-squares normal equations (matrix form). Data: A=[[1],[1],[1]], b=[1,−2,6].
<|tool|>lean
import Mathlib
theorem t (A : Matrix (Fin 3) (Fin 1) ℚ) (h1 : A = !![1; 1; 1]) : (A.transpose * A).mulVec ![5 / 3] = A.transpose.mulVec ![1, -2, 6] := by
  subst h1
  ext i
  fin_cases i
  simp only [Matrix.mulVec, dotProduct, Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.mul_apply, Matrix.transpose_apply, Matrix.of_apply, Matrix.cons_val', Matrix.cons_val_zero, Matrix.cons_val_succ, Matrix.empty_val', Matrix.cons_val_fin_one, add_zero]
  norm_num
<|/tool|>
<|A|>5/3<|/A|><|endoftext|>
```
```record
stage: 37.8
lane: stage37_least_squares_matrix
seed: 313
source: sampler
tool: lean
kind: value
tokens: 247
---
Task (least Squares Matrix Form): Solve the least-squares normal equations (matrix form). Setup: A=[[4],[4],[1]], b=[−1,−2,−4].
<|tool|>lean
import Mathlib
theorem t (A : Matrix (Fin 3) (Fin 1) ℚ) (h1 : A = !![4; 4; 1]) : (A.transpose * A).mulVec ![-16 / 33] = A.transpose.mulVec ![-1, -2, -4] := by
  subst h1
  ext i
  fin_cases i
  simp only [Matrix.mulVec, dotProduct, Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.mul_apply, Matrix.transpose_apply, Matrix.of_apply, Matrix.cons_val', Matrix.cons_val_zero, Matrix.cons_val_succ, Matrix.empty_val', Matrix.cons_val_fin_one, add_zero]
  norm_num
<|/tool|>
<|A|>−16/33<|/A|><|endoftext|>
```
```record
stage: 37.8
lane: stage37_least_squares_matrix_edge
seed: 1
source: sampler
tool: lean
kind: value
tokens: 239
---
Solve the least-squares normal equations (matrix form). Use the stated data: A=[[1],[3],[1]], b=[3,3,3].
<|tool|>lean
import Mathlib
theorem t (A : Matrix (Fin 3) (Fin 1) ℚ) (h1 : A = !![1; 3; 1]) : (A.transpose * A).mulVec ![15 / 11] = A.transpose.mulVec ![3, 3, 3] := by
  subst h1
  ext i
  fin_cases i
  simp only [Matrix.mulVec, dotProduct, Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.mul_apply, Matrix.transpose_apply, Matrix.of_apply, Matrix.cons_val', Matrix.cons_val_zero, Matrix.cons_val_succ, Matrix.empty_val', Matrix.cons_val_fin_one, add_zero]
  norm_num
<|/tool|>
<|A|>15/11<|/A|><|endoftext|>
```
```record
stage: 37.8
lane: stage37_least_squares_matrix_edge
seed: 206
source: sampler
tool: lean
kind: value
tokens: 245
---
Task (least Squares Matrix Form): Solve the least-squares normal equations (matrix form). Setup: A=[[3],[2],[2]], b=[−1,−1,−2].
<|tool|>lean
import Mathlib
theorem t (A : Matrix (Fin 3) (Fin 1) ℚ) (h1 : A = !![3; 2; 2]) : (A.transpose * A).mulVec ![-9 / 17] = A.transpose.mulVec ![-1, -1, -2] := by
  subst h1
  ext i
  fin_cases i
  simp only [Matrix.mulVec, dotProduct, Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.mul_apply, Matrix.transpose_apply, Matrix.of_apply, Matrix.cons_val', Matrix.cons_val_zero, Matrix.cons_val_succ, Matrix.empty_val', Matrix.cons_val_fin_one, add_zero]
  norm_num
<|/tool|>
<|A|>−9/17<|/A|><|endoftext|>
```

**37.9.** The derivative in w of (w x − y)² at the question's w, by `norm_num`
(the `deriv` simp set differentiates a polynomial in w).

Largest admitted record of seeds 1-400: seed 194, 110 tokens

```lane
stage: 37.9
lane: stage37_loss_gradient stage37_loss_gradient_edge
tool: lean
kind: value
type: int
hole-type: ℝ
op: squared_loss_derivative(n1, n2, n3)
exclude: search('^Compute this simple', q)
```

```record
stage: 37.9
lane: stage37_loss_gradient
seed: 2
source: sampler
tool: lean
kind: value
tokens: 106
---
Task (simple Loss Gradients): Compute ∂L/∂w for L=(wx−y)² (chain rule). Setup: w=−4, x=1, y=−3, L=(wx−y)².
<|tool|>lean
import Mathlib
theorem t : deriv (fun w : ℝ => (w * 1 + 3) ^ 2) (-4) = -2 := by
  norm_num
<|/tool|>
<|A|>−2<|/A|><|endoftext|>
```
```record
stage: 37.9
lane: stage37_loss_gradient
seed: 194
source: sampler
tool: lean
kind: value
tokens: 110
---
Task (simple Loss Gradients): Compute ∂L/∂w for L=(wx−y)² (chain rule). Setup: w=−3, x=5, y=−2, L=(wx−y)².
<|tool|>lean
import Mathlib
theorem t : deriv (fun w : ℝ => (w * 5 + 2) ^ 2) (-3) = -130 := by
  norm_num
<|/tool|>
<|A|>−130<|/A|><|endoftext|>
```
```record
stage: 37.9
lane: stage37_loss_gradient_edge
seed: 1
source: sampler
tool: lean
kind: value
tokens: 105
---
Compute exactly. Compute ∂L/∂w for L=(wx−y)² (chain rule). Inputs: w=−3, x=3, y=−3, L=(wx−y)².
<|tool|>lean
import Mathlib
theorem t : deriv (fun w : ℝ => (w * 3 + 3) ^ 2) (-3) = -36 := by
  norm_num
<|/tool|>
<|A|>−36<|/A|><|endoftext|>
```
```record
stage: 37.9
lane: stage37_loss_gradient_edge
seed: 373
source: sampler
tool: lean
kind: value
tokens: 108
---
Boundary simple Loss Gradients: Compute ∂L/∂w for L=(wx−y)² (chain rule). Data: w=−3, x=2, y=−1, L=(wx−y)².
<|tool|>lean
import Mathlib
theorem t : deriv (fun w : ℝ => (w * 2 + 1) ^ 2) (-3) = -20 := by
  norm_num
<|/tool|>
<|A|>−20<|/A|><|endoftext|>
```

**37.10.** λ = 1/b is written in place as `sympy.Rational(1, b)`; w has 2 or 3
entries, so λ's numbers are the 3rd and 4th or the 4th and 5th.

Largest admitted record of seeds 1-400: seed 278, 136 tokens

```lane
stage: 37.10
lane: stage37_regularization stage37_regularization_edge
tool: python
kind: value
type: record
read: penalty=$0,grad=[$1] => ($0, [$1])
op: len(n) == 4 => l2_penalty_gradient(d1, n3, n4)
op: len(n) == 5 => l2_penalty_gradient(d1, n4, n5)
exclude: search('^Compute this regularization', q)
```

```record
stage: 37.10
lane: stage37_regularization
seed: 3
source: sampler
tool: python
kind: value
tokens: 118
---
Regularization. Compute the L2 penalty λ|w|² and its gradient. Given w=[−1,3], λ=1/4.
<|tool|>python
import sympy
w = [-1, 3]
print((sympy.Rational(1, 4) * sum(x ** 2 for x in w), [2 * sympy.Rational(1, 4) * x for x in w]))
<|/tool|>
<|A|>penalty=5/2,grad=[−1/2,3/2]<|/A|><|endoftext|>
```
```record
stage: 37.10
lane: stage37_regularization
seed: 278
source: sampler
tool: python
kind: value
tokens: 136
---
Compute exactly. Compute the L2 penalty λ|w|² and its gradient. Inputs: w=[−2,−6,1], λ=1/10.
<|tool|>python
import sympy
w = [-2, -6, 1]
print((sympy.Rational(1, 10) * sum(x ** 2 for x in w), [2 * sympy.Rational(1, 10) * x for x in w]))
<|/tool|>
<|A|>penalty=41/10,grad=[−2/5,−6/5,1/5]<|/A|><|endoftext|>
```
```record
stage: 37.10
lane: stage37_regularization_edge
seed: 1
source: sampler
tool: python
kind: value
tokens: 121
---
Compute exactly. Compute the L2 penalty λ|w|² and its gradient. Inputs: w=[−2,−5], λ=1/4.
<|tool|>python
import sympy
w = [-2, -5]
print((sympy.Rational(1, 4) * sum(x ** 2 for x in w), [2 * sympy.Rational(1, 4) * x for x in w]))
<|/tool|>
<|A|>penalty=29/4,grad=[−1,−5/2]<|/A|><|endoftext|>
```
```record
stage: 37.10
lane: stage37_regularization_edge
seed: 137
source: sampler
tool: python
kind: value
tokens: 135
---
Task (regularization): Compute the L2 penalty λ|w|² and its gradient. Setup: w=[−1,−3,−3], λ=1/4.
<|tool|>python
import sympy
w = [-1, -3, -3]
print((sympy.Rational(1, 4) * sum(x ** 2 for x in w), [2 * sympy.Rational(1, 4) * x for x in w]))
<|/tool|>
<|A|>penalty=19/4,grad=[−1/2,−3/2,−3/2]<|/A|><|endoftext|>
```

**37.11.** The four ratios; one shape computes F1 as the harmonic mean of the
precision and the recall it binds. A count of 0 folds out of a sum (N-45).

Largest admitted record of seeds 1-400: seed 273, 170 tokens

```lane
stage: 37.11
lane: stage37_confusion_metrics
tool: python
kind: value
type: record
read: accuracy=$0,precision=$1,recall=$2,f1=$3 => ($0, $1, $2, $3)
op: confusion_metrics(n1, n2, n3, n4)
exclude: search('^Compute this confusion', q)
```

```record
stage: 37.11
lane: stage37_confusion_metrics
seed: 3
source: sampler
tool: python
kind: value
tokens: 155
---
Compute exactly. Compute accuracy, precision, recall, and F1. Inputs: tp=9, fp=2, tn=9, fn=5.
<|tool|>python
import sympy
print((sympy.Rational(9 + 9, 9 + 2 + 9 + 5), sympy.Rational(9, 9 + 2), sympy.Rational(9, 9 + 5), sympy.Rational(2 * 9, 2 * 9 + 2 + 5)))
<|/tool|>
<|A|>accuracy=18/25,precision=9/11,recall=9/14,f1=18/25<|/A|><|endoftext|>
```
```record
stage: 37.11
lane: stage37_confusion_metrics
seed: 273
source: sampler
tool: python
kind: value
tokens: 170
---
Work the exact case. Compute accuracy, precision, recall, and F1. Data: tp=11, fp=3, tn=11, fn=4.
<|tool|>python
import sympy
print((sympy.Rational(11 + 11, 11 + 3 + 11 + 4), sympy.Rational(11, 11 + 3), sympy.Rational(11, 11 + 4), sympy.Rational(2 * 11, 2 * 11 + 3 + 4)))
<|/tool|>
<|A|>accuracy=22/29,precision=11/14,recall=11/15,f1=22/29<|/A|><|endoftext|>
```

**37.12.** w has 3 to 5 entries, so the label is the 4th, 5th or 6th number.

Largest admitted record of seeds 1-400: seed 40, 134 tokens

```lane
stage: 37.12
lane: stage37_ml_assembly stage37_ml_assembly_edge
tool: python
kind: value
type: record
read: p=($0),ce=$1 => ([$0], $1)
op: len(n) == 4 => normalize_cross_entropy(d1, n4)
op: len(n) == 5 => normalize_cross_entropy(d1, n5)
op: len(n) == 6 => normalize_cross_entropy(d1, n6)
exclude: search('^Compute this mL', q)
```

```record
stage: 37.12
lane: stage37_ml_assembly
seed: 3
source: sampler
tool: python
kind: value
tokens: 131
---
ML Math Assembly. Assemble the normalized distribution p and the label cross-entropy. Given w=(8,4,2,1,1), label=4.
<|tool|>python
import sympy
w = (8, 4, 2, 1, 1)
p = [sympy.Rational(x, sum(w)) for x in w]
print((p, -sympy.log(p[4], 2)))
<|/tool|>
<|A|>p=(1/2,1/4,1/8,1/16,1/16),ce=4<|/A|><|endoftext|>
```
```record
stage: 37.12
lane: stage37_ml_assembly
seed: 40
source: sampler
tool: python
kind: value
tokens: 134
---
Task (mL Math Assembly): Assemble the normalized distribution p and the label cross-entropy. Setup: w=(4,1,1,2,8), label=1.
<|tool|>python
import sympy
w = (4, 1, 1, 2, 8)
p = [sympy.Rational(x, sum(w)) for x in w]
print((p, -sympy.log(p[1], 2)))
<|/tool|>
<|A|>p=(1/4,1/16,1/16,1/8,1/2),ce=4<|/A|><|endoftext|>
```
```record
stage: 37.12
lane: stage37_ml_assembly_edge
seed: 1
source: sampler
tool: python
kind: value
tokens: 109
---
Compute exactly. Assemble the normalized distribution p and the label cross-entropy. Inputs: w=(1,1,2), label=1.
<|tool|>python
import sympy
w = (1, 1, 2)
p = list(sympy.Matrix(w) / sum(w))
print((p, sympy.log(1 / p[1], 2)))
<|/tool|>
<|A|>p=(1/4,1/4,1/2),ce=2<|/A|><|endoftext|>
```
```record
stage: 37.12
lane: stage37_ml_assembly_edge
seed: 72
source: sampler
tool: python
kind: value
tokens: 134
---
Boundary mL Math Assembly: Assemble the normalized distribution p and the label cross-entropy. Data: w=(8,4,1,1,2), label=2.
<|tool|>python
import sympy
w = (8, 4, 1, 1, 2)
p = [sympy.Rational(x, sum(w)) for x in w]
print((p, -sympy.log(p[2], 2)))
<|/tool|>
<|A|>p=(1/2,1/4,1/16,1/16,1/8),ce=4<|/A|><|endoftext|>
```

## 4. None lanes

Four edge lanes (37.2, 37.4, 37.7, 37.11) draw an instance where the asked
quantity is undefined, and the DSL answer is a reject label
(`rejected:zero_label_probability`, `rejected:undefined_kl`,
`rejected:denominator_zero`, `rejected:metric_denominator_zero`) on every
draw. No template states the label, so the answer is not a function of the
question (DESIGN-GUIDE N-121). Example, 37.7 seed 1: "Compute exactly. Fit
y=mx+c by least squares. Inputs: xs=[1,1,1], ys=[2,0,3], n=3." →
`rejected:denominator_zero`.

37.6's edge lane is different: its values are constant ("Center the values
(subtract the mean). Data: values=[−4,−4,−4].") and the DSL answer is
`rejected:sigma_zero`. Centering needs no σ; the answer to the question is
[0, 0, 0]. That is a generator defect (reported to the repair queue by
W-LA33), and a record would teach either the wrong answer or an answer the
DSL does not write.

## 5. Contract check

- 37.3 draws 8 instances (8 distinct p) in each lane, with 4 answers. The
  frames vary, but the numbers repeat: a model can learn the 8 pairs. The
  lanes stay `record` because each instance is a real computation; the gate
  report lists them for the maintainer.
- 37.2's 6 answers are the integers 1-6 (−log₂ of a dyadic probability); the
  modal `3` is 32%.
- Leaks: the lane statistics flag 108/277 of 37.2 and 103/291 of 37.3. They
  are coincidences of small integers: 37.2's answer equals the label index or
  a numerator, and 37.3's entropy `1` (p=(1/2,1/2)) equals the numerators of
  p. No answer is a copy of a given that decides it.

## 6. Conventions

- The Python lanes print exact rationals (`sympy.Rational`); a list prints
  with sympy's `[3/19, 6/19]`, which the comparator reads against the DSL's
  `(3/19,6/19)` as the same tuple.
- 37.12 asks for −log₂ p_label; the op refuses a label probability that is
  not a power of 2 (the generator draws dyadic weights, so no real draw is
  refused).

## 7. Open questions for the maintainer

- 37.3 has 8 instances per lane: keep, or ask for a wider generator?
- 37.1 is named "Logits and Softmax" but asks to normalize weights. The
  excluded frame says softmax; the others do not. Is the stage's name the
  defect, or the frame?

## 8. Not verified

- The lint result and the admission numbers are in the W-LA33 gate file.
- The kernel check covers the admitted draws of seeds 1-400 only.
