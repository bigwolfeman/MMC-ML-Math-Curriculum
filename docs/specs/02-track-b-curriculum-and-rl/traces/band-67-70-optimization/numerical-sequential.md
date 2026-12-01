# Trace family: numerical and sequential optimization (band 69: gradient descent, Newton, conditioning, least squares, logistic loss, regularization, assembly; band 70: Bellman backup, policy evaluation, policy improvement, DP knapsack, minimax, sequential assembly)

Status: written to [STYLE.md](../STYLE.md) v3.0 (2026-10-17, W-OPT67); the `lint_records.py` result is in the W-OPT67 gate file (N5).

Spec: [Spec 02](../../../02-track-b-curriculum-and-rl.md). Contract: [STYLE.md](../STYLE.md). Author: W-OPT67 (Spec 03 stage building, T-703). Date: 2026-10-17. Measured at `d8278a3` (working tree), SmolLM2-135M tokenizer, seeds 1-400, difficulty 1.0.

Op lanes: migrated

Every lane block of this file is an op lane (STYLE v3.0 §8.5). The Lean ops
are in `ops/lean_optimization_b.py` (69.1-69.3, 69.6) and
`ops/lean_linalg.py` (69.4 reuses `normal_equation_solution` of 33.9 and
37.8); the Python ops are in `ops/optimization_b.py` (all W-OPT67 except the
reused op). Each op computes the value from the question's numbers and
refuses a guess that is not that value; each op refuses an instance its
statement or program does not describe (`op_arg_type`).

**Result.** 58 lanes. 30 `record` (16 Lean, 14 Python), 0 `beside`, 28 `none`.
The admission numbers are in the W-OPT67 gate file (N4).

## 1. Substages covered

All in `src/olympiad_data/generators/optimization/numerical_sequential.py`.
Every stage registers one generator.

| id | name | generator | tool | what the record states or prints |
|---|---|---|---|---|
| 69.1 | gradient descent updates | `stage69_gradient_descent_69_1` | Lean | `x₀ − η · deriv (fun x => a (x − h)²) x₀ = ?1` |
| 69.2 | Newton updates | `stage69_newton_69_2` | Lean | `x₀ − deriv f x₀ / deriv (deriv f) x₀ = ?1` for the cubic f |
| 69.3 | conditioning and curvature | `stage69_conditioning_69_3` | Lean | `sSup (spectrum ℝ H) / sInf (spectrum ℝ H) = ?1` |
| 69.4 | least squares | `stage69_least_squares_69_4` | Lean | the normal equation `(Aᵀ A) x̂ = Aᵀ b`, as 33.9 |
| 69.5 | cross-entropy logistic atoms | `stage69_logistic_ce_69_5` | none | |
| 69.6 | regularization | `stage69_regularization_69_6` | Lean | `{w | ∀ u, L w ≤ L u} = {?1}`: the minimizer of the ridge or L1 loss |
| 69.7 | ML optimization assembly | `stage69_ml_assembly_69_7` | none | |
| 70.1 | Bellman recurrence | `stage70_bellman_70_1` | Python | V = max (or min) of Q and the set of actions that attain it |
| 70.2 | policy evaluation, tiny MDP | `stage70_policy_evaluation_70_2` | Python | V = r + γ · Σ P(s′) V(s′) |
| 70.3 | policy improvement | `stage70_policy_improvement_70_3` | none | |
| 70.4 | DP optimization | `stage70_dp_optimization_70_4` | none | |
| 70.5 | minimax optimization | `stage70_minimax_70_5` | Python | max over moves of the min over replies, and the moves that attain it |
| 70.6 | sequential optimization assembly | `stage70_sequential_assembly_70_6` | Python | as 70.1, with the actions train and wait |

```coverage
stages: 69.1 69.2 69.3 69.4 69.5 69.6 69.7 70.1 70.2 70.3 70.4 70.5 70.6
stage | lane | tool | status | note
69.1 | stage69_gradient_descent | lean | record | 52 answers, 106 instances, modal 5%
69.1 | stage69_gradient_descent_large_step | lean | record | 80 answers, 120 instances, modal 4%
69.1 | stage69_gradient_descent_negative_start | lean | record | 45 answers, 67 instances, modal 7%
69.1 | stage69_gradient_descent_one_step | lean | none | copy: η = 1/(2a) on 63/63 draws, so x₁ = h, a number the question writes (`a=1; h=−4; x_0=−5; eta=1/2` answers `x_1=−4`) (§4)
69.1 | stage69_gradient_descent_zero_step | lean | none | copy: η = 0 on 35/35 draws, so x₁ = x₀ (`x_0=3; eta=0` answers `x_1=3`) (§4)
69.2 | stage69_newton | lean | record | 132 answers, 159 instances, modal 4%; over 512: 166/166 admitted rows in the trained form (max 543 tokens), see stage69_newton_rational_start
69.2 | stage69_newton_flat_cubic | lean | none | constant: `rejected:H_0=0` on 18/18 draws (3 instances), a label (§4)
69.2 | stage69_newton_rational_start | lean | record | 48 answers, 52 instances, modal 4%; over 512: 53/53 admitted rows in the trained form (max 560 tokens): the proof states f′ and f″ with `HasDerivAt` (`simp` does not compute `deriv` of the cubic's lambda: probes p12 a-c fail) and the statement writes x₀ = p/q three times
69.2 | stage69_newton_scaled | lean | record | 114 answers, 120 instances, modal 2%; over 512: 120/120 admitted rows in the trained form (max 542 tokens), see stage69_newton_rational_start
69.2 | stage69_newton_zero_hessian | lean | none | constant: `rejected:H_0=0` on 43/43 draws, a label (§4)
69.3 | stage69_conditioning | lean | record | 44 answers, 59 instances, modal 12%; over 512: 98/98 admitted rows in the trained form (max 540 tokens), see stage69_conditioning_coupled_2x2
69.3 | stage69_conditioning_coupled_2x2 | lean | record | 47 answers, 115 instances, modal 12%; over 512: 154/154 admitted rows in the trained form (max 549 tokens): the spectrum proof (`lean_linalg._spectrum_proof`, as 33.13) writes the trace, the determinant and the characteristic polynomial's two roots for every H
69.3 | stage69_conditioning_isotropic | lean | none | constant: `kappa=1` on 51/51 draws; the question writes H = mI (`H=[[2,0],[0,2]]`) (§4)
69.3 | stage69_conditioning_singular | lean | none | constant: `rejected:lambda_min=0` on 61/61 draws, a label (§4)
69.3 | stage69_conditioning_wide | lean | record | 17 answers, 28 instances, modal 11%; over 512: 36/36 admitted rows in the trained form (max 547 tokens), see stage69_conditioning_coupled_2x2
69.4 | stage69_least_squares | lean | record | 48 answers, 53 instances, modal 4%
69.4 | stage69_least_squares_rank_zero | lean | none | constant: `rejected:rank_zero` on 50/50 draws, a label (§4)
69.4 | stage69_least_squares_signed | lean | record | 212 answers, 257 instances, modal 3%
69.4 | stage69_least_squares_wide | lean | record | 37 answers, 40 instances, modal 8%
69.5 | stage69_logistic_ce | lean | none | `x=6; y=1; p=1/64` answers `grad=−189/32,CE=6`: the question names neither quantity, states no log base (CE=6 is log₂ 64) and does not say which variable the gradient is taken in (§4)
69.5 | stage69_logistic_ce_half_prob | lean | none | as stage69_logistic_ce (§4)
69.5 | stage69_logistic_ce_label_zero | lean | none | as stage69_logistic_ce (§4)
69.5 | stage69_logistic_ce_log_zero | lean | none | constant: `rejected:log(0)` on 21/21 draws, a label (§4)
69.5 | stage69_logistic_ce_perfect | lean | none | constant: `grad=0,CE=0` on 37/37 draws (§4)
69.6 | stage69_regularization | lean | record | 68 answers, 88 instances, modal 5%
69.6 | stage69_regularization_l1_negative | lean | record | 8 answers, 23 instances, modal 27%
69.6 | stage69_regularization_l1_positive | lean | record | 8 answers, 26 instances, modal 21%
69.6 | stage69_regularization_l1_zero | lean | record | `w_star=0` on 81/81 draws (38 instances): the lane is the draws with abs(z) ≤ λ, which the question's numbers decide, and the 0 is the soft threshold's value there; template group with l1_negative and l1_positive (answers −8..8 over the group), see §5
69.6 | stage69_regularization_zero_lambda | lean | none | copy: λ = 0 on 26/26 draws, so w* = y (`y=4; lambda=0` answers `w_star=4`) (§4)
69.7 | stage69_ml_assembly | lean | none | `J=1/2(w−y)²+lambda/2·w²; w_0=−6; y=−5; lambda=0; eta=3/4` answers `w_1=−21/4,J_1=1/32`: two fields, and the question asks for neither (§4)
69.7 | stage69_ml_assembly_small_step | lean | none | as stage69_ml_assembly (§4)
69.7 | stage69_ml_assembly_value_increase | lean | none | as stage69_ml_assembly (§4)
69.7 | stage69_ml_assembly_zero_grad | lean | none | as stage69_ml_assembly (§4)
70.1 | stage70_bellman | python | record | 18 answers, 109 instances, modal 10%
70.1 | stage70_bellman_min_cost | python | record | 28 answers, 123 instances, modal 9%
70.1 | stage70_bellman_negative_reward | python | record | 9 answers, 19 instances, modal 21%
70.1 | stage70_bellman_tie | python | record | 16 answers, 16 instances, modal 12%
70.2 | stage70_policy_evaluation | python | record | 86 answers, 110 instances, modal 4%
70.2 | stage70_policy_evaluation_deterministic | python | record | degenerate: γ = 0 (29/163), where V = r, a copy; 70 answers, 133 instances, modal 5%
70.2 | stage70_policy_evaluation_invalid_probability | python | none | constant: `rejected:probability_sum` on 37/37 draws, a label (§4)
70.2 | stage70_policy_evaluation_negative_reward | python | record | 46 answers, 53 instances, modal 6%
70.2 | stage70_policy_evaluation_zero_gamma | python | none | copy: γ = 0 on 37/37 draws, so V = r (`r=2; gamma=0` answers `V_pi=2`) (§4)
70.3 | stage70_policy_improvement | python | none | `pi_old=b; Q(a)=−4; Q(b)=3` answers `pi_new={b},A=0`: the advantage A is a field the question does not ask for (§4)
70.3 | stage70_policy_improvement_dominated_old | python | none | as stage70_policy_improvement (§4)
70.3 | stage70_policy_improvement_negative | python | none | as stage70_policy_improvement (§4)
70.3 | stage70_policy_improvement_tie | python | none | as stage70_policy_improvement; modal `pi_new={a,b},A=0` 68% (§4)
70.4 | stage70_dp_optimization | python | none | `knapsack; C=2; items=(1,3),(1,12)` does not say which item number is the weight or whether an item repeats; reading (v, w) changes the answer on 294/400 draws of the stage and allowing repeats on 195/400 (§4)
70.4 | stage70_dp_optimization_capacity_zero | python | none | constant: `opt=0` on 78/78 draws (§4)
70.4 | stage70_dp_optimization_skip_heavy | python | none | as stage70_dp_optimization (§4)
70.4 | stage70_dp_optimization_tie | python | none | as stage70_dp_optimization; 5 draws (§4)
70.5 | stage70_minimax | python | record | 18 answers, 170 instances, modal 9%
70.5 | stage70_minimax_negative | python | record | 10 answers, 34 instances, modal 24%
70.5 | stage70_minimax_prune_bound | python | record | 26 answers, 74 instances, modal 11%
70.5 | stage70_minimax_tie | python | record | 13 answers, 106 instances, modal 11%
70.6 | stage70_sequential_assembly | python | record | 18 answers, 140 instances, modal 13%
70.6 | stage70_sequential_assembly_negative | python | record | 13 answers, 36 instances, modal 23%
70.6 | stage70_sequential_assembly_terminal | python | none | constant: `V=0,a*={}` on 61/61 draws (1 instance, `state=s_T; actions={}`) (§4)
70.6 | stage70_sequential_assembly_tie | python | record | 13 answers, 13 instances, modal 17%
```

## 2. Tool

Band 69 passes the probe of STYLE §6.1 where the asked value is a calculus
or linear-algebra notion Mathlib states:

- 69.1 states the gradient step with `deriv`; 69.2 states the Newton step
  with `deriv` and `deriv (deriv f)`, proved through `HasDerivAt` of the
  cubic; 69.3 states κ with `spectrum ℝ H`, `sSup` and `sInf`, proved by
  computing the spectrum (as 33.x); 69.4 states the normal equation; 69.6
  states the minimizer as the set of w with L w ≤ L u for every u. The value
  is a hole, so the statement is what the stage teaches, not the arithmetic.
- 69.5 and 69.7 are `none` for reasons of the question, not of the tool (§4).

Band 70 is Python. The answers name actions (`a*={b}`, `move={L,R}`), which
no Lean hole holds, and 70.2's V is the arithmetic of a definition: a Lean
statement of r + γ Σ P V would be the arithmetic itself, a shadow of the
question (§6.1). The Python ops teach `max`, `min`, `sorted` over a dict or
over (name, value) pairs, `zip`, `sum`, `fractions.Fraction` and
`sympy.Rational`, with two or three program shapes each.

The band-70 questions write their data in prose (`Q(a)=−6; Q(b)=0`). The
action names `a`, `b`, `train`, `wait` and the moves `L`, `R` are the same on
every draw of a stage; each op line's `search(...)` predicate pins that
shape, so the names a program writes are the question's on every draw it
compiles.

## 3. Tool records

**69.1.** One gradient step on f = a(x − h)². The question writes a and η
as an integer or a fraction p/q (two numbers), so one op line per shape
reads them. The `x_0` subscript is wording (`wording: 0`).

Largest admitted record of seeds 1-400: seed 29, 130 tokens

```lane
stage: 69.1
lane: stage69_gradient_descent stage69_gradient_descent_large_step stage69_gradient_descent_negative_start
tool: lean
kind: value
type: rational
read: x_1=$0 => $0
hole-type: ℝ
wording: 0
op: search('f=a[(]x−h[)]²; a=[0-9]+; h=−?[0-9]+; x_0=−?[0-9]+; eta=[0-9]+[.:]', q) => gd_step_ii(n1, n2, n3, n4, n5)
op: search('f=a[(]x−h[)]²; a=[0-9]+; h=−?[0-9]+; x_0=−?[0-9]+; eta=[0-9]+/[0-9]+[.:]', q) => gd_step_if(n1, n2, n3, n4, n5, n6)
op: search('f=a[(]x−h[)]²; a=[0-9]+/[0-9]+; h=−?[0-9]+; x_0=−?[0-9]+; eta=[0-9]+[.:]', q) => gd_step_fi(n1, n2, n3, n4, n5, n6)
op: search('f=a[(]x−h[)]²; a=[0-9]+/[0-9]+; h=−?[0-9]+; x_0=−?[0-9]+; eta=[0-9]+/[0-9]+[.:]', q) => gd_step_ff(n1, n2, n3, n4, n5, n6, n7)
```

```record
stage: 69.1
lane: stage69_gradient_descent
seed: 1
source: sampler
tool: lean
kind: value
tokens: 114
---
Gradient Descent Updates: compute the exact optimization atom for f=a(x−h)²; a=1; h=4; x_0=6; eta=3/4.
<|tool|>lean
import Mathlib
theorem t : (6 : ℝ) - 3 / 4 * deriv (fun x : ℝ => 1 * (x - 4) ^ 2) 6 = 3 := by
  norm_num
<|/tool|>
<|A|>x_1=3<|/A|><|endoftext|>
```
```record
stage: 69.1
lane: stage69_gradient_descent_large_step
seed: 3
source: sampler
tool: lean
kind: value
tokens: 113
---
Compute Gradient Descent Updates; keep the arithmetic exact for f=a(x−h)²; a=1; h=4; x_0=2; eta=3/2.
<|tool|>lean
import Mathlib
theorem t : (2 : ℝ) - 3 / 2 * deriv (fun x : ℝ => 1 * (x - 4) ^ 2) 2 = 8 := by
  norm_num
<|/tool|>
<|A|>x_1=8<|/A|><|endoftext|>
```
```record
stage: 69.1
lane: stage69_gradient_descent_negative_start
seed: 29
source: sampler
tool: lean
kind: value
tokens: 130
---
Gradient Descent Updates: compute the exact optimization atom for f=a(x−h)²; a=1/2; h=−4; x_0=−1; eta=3/4.
<|tool|>lean
import Mathlib
theorem t : (-1 : ℝ) - 3 / 4 * deriv (fun x : ℝ => 1 / 2 * (x - (-4)) ^ 2) (-1) = -13 / 4 := by
  norm_num
<|/tool|>
<|A|>x_1=−13/4<|/A|><|endoftext|>
```

**69.2.** One Newton step for the stationary point of the cubic
f = ax³ + px² + qx. The proof states f′ and f″ with `HasDerivAt`, then
rewrites `deriv` with them. The op refuses f″(x₀) = 0.

Largest admitted record of seeds 1-400: seed 257, 542 tokens

```lane
stage: 69.2
lane: stage69_newton stage69_newton_rational_start stage69_newton_scaled
tool: lean
kind: value
type: rational
read: x_1=$0 => $0
hole-type: ℝ
wording: 0
op: search('f=ax³[+]px²[+]qx; a=[0-9]+; p=−?[0-9]+; q=−?[0-9]+; x_0=−?[0-9]+[.:]', q) => newton_step_i(n1, n2, n3, n4, n5)
op: search('f=ax³[+]px²[+]qx; a=[0-9]+; p=−?[0-9]+; q=−?[0-9]+; x_0=−?[0-9]+/[0-9]+[.:]', q) => newton_step_f(n1, n2, n3, n4, n5, n6)
```

```record
stage: 69.2
lane: stage69_newton
seed: 2
source: sampler
tool: lean
kind: value
tokens: 510
---
Resolve Newton Updates over the stated finite symbolic data f=ax³+px²+qx; a=1; p=1; q=−1; x_0=5.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : f = fun x : ℝ => 1 * x ^ 3 + 1 * x ^ 2 + (-1) * x) : (5 : ℝ) - deriv f 5 / deriv (deriv f) 5 = 19 / 8 := by
  subst h1
  have h2 : ∀ x : ℝ, HasDerivAt (fun x : ℝ => 1 * x ^ 3 + 1 * x ^ 2 + (-1) * x) (1 * (3 * x ^ 2) + 1 * (2 * x) + (-1)) x := by
    intro x
    exact ((((hasDerivAt_pow 3 x).const_mul (1 : ℝ)).fun_add ((hasDerivAt_pow 2 x).const_mul (1 : ℝ))).fun_add ((hasDerivAt_id' x).const_mul ((-1) : ℝ))).congr_deriv (by norm_num)
  have h3 : ∀ x : ℝ, HasDerivAt (fun x : ℝ => 1 * (3 * x ^ 2) + 1 * (2 * x) + (-1)) (1 * (3 * (2 * x)) + 1 * 2) x := by
    intro x
    exact (((((hasDerivAt_pow 2 x).const_mul (3 : ℝ)).const_mul (1 : ℝ)).fun_add (((hasDerivAt_id' x).const_mul (2 : ℝ)).const_mul (1 : ℝ))).add_const ((-1) : ℝ)).congr_deriv (by norm_num)
  rw [funext fun x : ℝ => (h2 x).deriv, (h3 5).deriv]
  norm_num
<|/tool|>
<|A|>x_1=19/8<|/A|><|endoftext|>
```
```record
stage: 69.2
lane: stage69_newton_rational_start
seed: 4
source: sampler
tool: lean
kind: value
tokens: 529
---
Use exact rational arithmetic for Newton Updates; data f=ax³+px²+qx; a=1; p=1; q=−8; x_0=1/4.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : f = fun x : ℝ => 1 * x ^ 3 + 1 * x ^ 2 + (-8) * x) : (1 / 4 : ℝ) - deriv f (1 / 4) / deriv (deriv f) (1 / 4) = 131 / 56 := by
  subst h1
  have h2 : ∀ x : ℝ, HasDerivAt (fun x : ℝ => 1 * x ^ 3 + 1 * x ^ 2 + (-8) * x) (1 * (3 * x ^ 2) + 1 * (2 * x) + (-8)) x := by
    intro x
    exact ((((hasDerivAt_pow 3 x).const_mul (1 : ℝ)).fun_add ((hasDerivAt_pow 2 x).const_mul (1 : ℝ))).fun_add ((hasDerivAt_id' x).const_mul ((-8) : ℝ))).congr_deriv (by norm_num)
  have h3 : ∀ x : ℝ, HasDerivAt (fun x : ℝ => 1 * (3 * x ^ 2) + 1 * (2 * x) + (-8)) (1 * (3 * (2 * x)) + 1 * 2) x := by
    intro x
    exact (((((hasDerivAt_pow 2 x).const_mul (3 : ℝ)).const_mul (1 : ℝ)).fun_add (((hasDerivAt_id' x).const_mul (2 : ℝ)).const_mul (1 : ℝ))).add_const ((-8) : ℝ)).congr_deriv (by norm_num)
  rw [funext fun x : ℝ => (h2 x).deriv, (h3 (1 / 4)).deriv]
  norm_num
<|/tool|>
<|A|>x_1=131/56<|/A|><|endoftext|>
```
```record
stage: 69.2
lane: stage69_newton_scaled
seed: 1
source: sampler
tool: lean
kind: value
tokens: 509
---
Newton Updates: compute the exact optimization atom for f=ax³+px²+qx; a=2; p=4; q=−3; x_0=1.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : f = fun x : ℝ => 2 * x ^ 3 + 4 * x ^ 2 + (-3) * x) : (1 : ℝ) - deriv f 1 / deriv (deriv f) 1 = 9 / 20 := by
  subst h1
  have h2 : ∀ x : ℝ, HasDerivAt (fun x : ℝ => 2 * x ^ 3 + 4 * x ^ 2 + (-3) * x) (2 * (3 * x ^ 2) + 4 * (2 * x) + (-3)) x := by
    intro x
    exact ((((hasDerivAt_pow 3 x).const_mul (2 : ℝ)).fun_add ((hasDerivAt_pow 2 x).const_mul (4 : ℝ))).fun_add ((hasDerivAt_id' x).const_mul ((-3) : ℝ))).congr_deriv (by norm_num)
  have h3 : ∀ x : ℝ, HasDerivAt (fun x : ℝ => 2 * (3 * x ^ 2) + 4 * (2 * x) + (-3)) (2 * (3 * (2 * x)) + 4 * 2) x := by
    intro x
    exact (((((hasDerivAt_pow 2 x).const_mul (3 : ℝ)).const_mul (2 : ℝ)).fun_add (((hasDerivAt_id' x).const_mul (2 : ℝ)).const_mul (4 : ℝ))).add_const ((-3) : ℝ)).congr_deriv (by norm_num)
  rw [funext fun x : ℝ => (h2 x).deriv, (h3 1).deriv]
  norm_num
<|/tool|>
<|A|>x_1=9/20<|/A|><|endoftext|>
```
```record
stage: 69.2
lane: stage69_newton_rational_start
seed: 257
source: sampler
tool: lean
kind: value
tokens: 542
---
Resolve Newton Updates over the stated finite symbolic data f=ax³+px²+qx; a=3; p=−2; q=−9; x_0=3/4.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : f = fun x : ℝ => 3 * x ^ 3 + (-2) * x ^ 2 + (-9) * x) : (3 / 4 : ℝ) - deriv f (3 / 4) / deriv (deriv f) (3 / 4) = 225 / 152 := by
  subst h1
  have h2 : ∀ x : ℝ, HasDerivAt (fun x : ℝ => 3 * x ^ 3 + (-2) * x ^ 2 + (-9) * x) (3 * (3 * x ^ 2) + (-2) * (2 * x) + (-9)) x := by
    intro x
    exact ((((hasDerivAt_pow 3 x).const_mul (3 : ℝ)).fun_add ((hasDerivAt_pow 2 x).const_mul ((-2) : ℝ))).fun_add ((hasDerivAt_id' x).const_mul ((-9) : ℝ))).congr_deriv (by norm_num)
  have h3 : ∀ x : ℝ, HasDerivAt (fun x : ℝ => 3 * (3 * x ^ 2) + (-2) * (2 * x) + (-9)) (3 * (3 * (2 * x)) + (-2) * 2) x := by
    intro x
    exact (((((hasDerivAt_pow 2 x).const_mul (3 : ℝ)).const_mul (3 : ℝ)).fun_add (((hasDerivAt_id' x).const_mul (2 : ℝ)).const_mul ((-2) : ℝ))).add_const ((-9) : ℝ)).congr_deriv (by norm_num)
  rw [funext fun x : ℝ => (h2 x).deriv, (h3 (3 / 4)).deriv]
  norm_num
<|/tool|>
<|A|>x_1=225/152<|/A|><|endoftext|>
```

**69.3.** κ of a symmetric positive definite 2×2 matrix: the op computes the
two eigenvalues and refuses a matrix that is not symmetric, whose eigenvalues
are not two distinct rationals, or not positive; the proof computes the spectrum, then `csSup_pair` and
`csInf_pair`.

Largest admitted record of seeds 1-400: seed 177, 527 tokens

```lane
stage: 69.3
lane: stage69_conditioning stage69_conditioning_coupled_2x2 stage69_conditioning_wide
tool: lean
kind: value
type: rational
read: kappa=$0 => $0
hole-type: ℝ
op: search('H=\\[\\[[0-9]+,−?[0-9]+\\],\\[−?[0-9]+,[0-9]+\\]\\][.:]', q) => condition_number(d1)
```

```record
stage: 69.3
lane: stage69_conditioning
seed: 7
source: sampler
tool: lean
kind: value
tokens: 494
---
Compute Conditioning and Curvature; keep the arithmetic exact for H=[[4,0],[0,8]].
<|tool|>lean
import Mathlib
theorem t (H : Matrix (Fin 2) (Fin 2) ℝ) (h1 : H = !![4, 0; 0, 8]) : sSup (spectrum ℝ H) / sInf (spectrum ℝ H) = 2 := by
  subst h1
  have h2 : spectrum ℝ (!![4, 0; 0, 8] : Matrix (Fin 2) (Fin 2) ℝ) = {4, 8} := by
    have h1 : (!![4, 0; 0, 8] : Matrix (Fin 2) (Fin 2) ℝ).trace = 12 := by norm_num [Matrix.trace_fin_two]
    have h2 : (!![4, 0; 0, 8] : Matrix (Fin 2) (Fin 2) ℝ).det = 32 := by norm_num [Matrix.det_fin_two_of]
    ext x
    rw [Matrix.mem_spectrum_iff_isRoot_charpoly, Matrix.charpoly_fin_two, h1, h2]
    simp only [Polynomial.IsRoot.def, Polynomial.eval_add, Polynomial.eval_sub, Polynomial.eval_mul, Polynomial.eval_pow, Polynomial.eval_X, Polynomial.eval_C, Set.mem_insert_iff, Set.mem_singleton_iff]
    constructor
    · intro h3
      have h4 : (x - 4) * (x - 8) = 0 := by linear_combination h3
      rcases mul_eq_zero.1 h4 with h5 | h5
      · left
        linarith
      · right
        linarith
    · rintro (h3 | h3) <;> subst h3 <;> norm_num
  rw [h2, csSup_pair, csInf_pair]
  norm_num
<|/tool|>
<|A|>kappa=2<|/A|><|endoftext|>
```
```record
stage: 69.3
lane: stage69_conditioning_coupled_2x2
seed: 2
source: sampler
tool: lean
kind: value
tokens: 492
---
Compute Conditioning and Curvature; keep the arithmetic exact for H=[[2,2],[2,5]].
<|tool|>lean
import Mathlib
theorem t (H : Matrix (Fin 2) (Fin 2) ℝ) (h1 : H = !![2, 2; 2, 5]) : sSup (spectrum ℝ H) / sInf (spectrum ℝ H) = 6 := by
  subst h1
  have h2 : spectrum ℝ (!![2, 2; 2, 5] : Matrix (Fin 2) (Fin 2) ℝ) = {1, 6} := by
    have h1 : (!![2, 2; 2, 5] : Matrix (Fin 2) (Fin 2) ℝ).trace = 7 := by norm_num [Matrix.trace_fin_two]
    have h2 : (!![2, 2; 2, 5] : Matrix (Fin 2) (Fin 2) ℝ).det = 6 := by norm_num [Matrix.det_fin_two_of]
    ext x
    rw [Matrix.mem_spectrum_iff_isRoot_charpoly, Matrix.charpoly_fin_two, h1, h2]
    simp only [Polynomial.IsRoot.def, Polynomial.eval_add, Polynomial.eval_sub, Polynomial.eval_mul, Polynomial.eval_pow, Polynomial.eval_X, Polynomial.eval_C, Set.mem_insert_iff, Set.mem_singleton_iff]
    constructor
    · intro h3
      have h4 : (x - 1) * (x - 6) = 0 := by linear_combination h3
      rcases mul_eq_zero.1 h4 with h5 | h5
      · left
        linarith
      · right
        linarith
    · rintro (h3 | h3) <;> subst h3 <;> norm_num
  rw [h2, csSup_pair, csInf_pair]
  norm_num
<|/tool|>
<|A|>kappa=6<|/A|><|endoftext|>
```
```record
stage: 69.3
lane: stage69_conditioning_wide
seed: 5
source: sampler
tool: lean
kind: value
tokens: 498
---
Conditioning and Curvature ledger with H=[[7,6],[6,7]]: give the exact answer.
<|tool|>lean
import Mathlib
theorem t (H : Matrix (Fin 2) (Fin 2) ℝ) (h1 : H = !![7, 6; 6, 7]) : sSup (spectrum ℝ H) / sInf (spectrum ℝ H) = 13 := by
  subst h1
  have h2 : spectrum ℝ (!![7, 6; 6, 7] : Matrix (Fin 2) (Fin 2) ℝ) = {1, 13} := by
    have h1 : (!![7, 6; 6, 7] : Matrix (Fin 2) (Fin 2) ℝ).trace = 14 := by norm_num [Matrix.trace_fin_two]
    have h2 : (!![7, 6; 6, 7] : Matrix (Fin 2) (Fin 2) ℝ).det = 13 := by norm_num [Matrix.det_fin_two_of]
    ext x
    rw [Matrix.mem_spectrum_iff_isRoot_charpoly, Matrix.charpoly_fin_two, h1, h2]
    simp only [Polynomial.IsRoot.def, Polynomial.eval_add, Polynomial.eval_sub, Polynomial.eval_mul, Polynomial.eval_pow, Polynomial.eval_X, Polynomial.eval_C, Set.mem_insert_iff, Set.mem_singleton_iff]
    constructor
    · intro h3
      have h4 : (x - 1) * (x - 13) = 0 := by linear_combination h3
      rcases mul_eq_zero.1 h4 with h5 | h5
      · left
        linarith
      · right
        linarith
    · rintro (h3 | h3) <;> subst h3 <;> norm_num
  rw [h2, csSup_pair, csInf_pair]
  norm_num
<|/tool|>
<|A|>kappa=13<|/A|><|endoftext|>
```
```record
stage: 69.3
lane: stage69_conditioning_coupled_2x2
seed: 177
source: sampler
tool: lean
kind: value
tokens: 527
---
Conditioning and Curvature: compute the exact optimization atom for H=[[20,−12],[−12,13]].
<|tool|>lean
import Mathlib
theorem t (H : Matrix (Fin 2) (Fin 2) ℝ) (h1 : H = !![20, -12; -12, 13]) : sSup (spectrum ℝ H) / sInf (spectrum ℝ H) = 29 / 4 := by
  subst h1
  have h2 : spectrum ℝ (!![20, -12; -12, 13] : Matrix (Fin 2) (Fin 2) ℝ) = {4, 29} := by
    have h1 : (!![20, -12; -12, 13] : Matrix (Fin 2) (Fin 2) ℝ).trace = 33 := by norm_num [Matrix.trace_fin_two]
    have h2 : (!![20, -12; -12, 13] : Matrix (Fin 2) (Fin 2) ℝ).det = 116 := by norm_num [Matrix.det_fin_two_of]
    ext x
    rw [Matrix.mem_spectrum_iff_isRoot_charpoly, Matrix.charpoly_fin_two, h1, h2]
    simp only [Polynomial.IsRoot.def, Polynomial.eval_add, Polynomial.eval_sub, Polynomial.eval_mul, Polynomial.eval_pow, Polynomial.eval_X, Polynomial.eval_C, Set.mem_insert_iff, Set.mem_singleton_iff]
    constructor
    · intro h3
      have h4 : (x - 4) * (x - 29) = 0 := by linear_combination h3
      rcases mul_eq_zero.1 h4 with h5 | h5
      · left
        linarith
      · right
        linarith
    · rintro (h3 | h3) <;> subst h3 <;> norm_num
  rw [h2, csSup_pair, csInf_pair]
  norm_num
<|/tool|>
<|A|>kappa=29/4<|/A|><|endoftext|>
```

**69.4.** The least-squares x̂ of one column A: the normal equation of 33.9
and 37.8. The question writes A as a flat vector `A=(6,1)`, which the op
reads as the one column.

Largest admitted record of seeds 1-400: seed 27, 243 tokens

```lane
stage: 69.4
lane: stage69_least_squares stage69_least_squares_signed stage69_least_squares_wide
tool: lean
kind: value
type: rational
read: x_hat=$0 => $0
hole-type: ℚ
op: search('A=[(]−?[0-9]+(,−?[0-9]+)+[)]; b=[(]−?[0-9]+(,−?[0-9]+)+[)][.:]', q) => normal_equation_solution(d1, d2)
```

```record
stage: 69.4
lane: stage69_least_squares
seed: 4
source: sampler
tool: lean
kind: value
tokens: 225
---
Least Squares Optimization: compute the exact optimization atom for A=(6,1); b=(1,−4).
<|tool|>lean
import Mathlib
theorem t (A : Matrix (Fin 2) (Fin 1) ℚ) (h1 : A = !![6; 1]) : (A.transpose * A).mulVec ![2 / 37] = A.transpose.mulVec ![1, -4] := by
  subst h1
  ext i
  fin_cases i
  simp only [Matrix.mulVec, dotProduct, Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.mul_apply, Matrix.transpose_apply, Matrix.of_apply, Matrix.cons_val', Matrix.cons_val_zero, Matrix.cons_val_succ, Matrix.empty_val', Matrix.cons_val_fin_one, add_zero]
  norm_num
<|/tool|>
<|A|>x_hat=2/37<|/A|><|endoftext|>
```
```record
stage: 69.4
lane: stage69_least_squares_signed
seed: 1
source: sampler
tool: lean
kind: value
tokens: 230
---
Least Squares Optimization ledger with A=(−4,−1); b=(−5,1): give the exact answer.
<|tool|>lean
import Mathlib
theorem t (A : Matrix (Fin 2) (Fin 1) ℚ) (h1 : A = !![-4; -1]) : (A.transpose * A).mulVec ![19 / 17] = A.transpose.mulVec ![-5, 1] := by
  subst h1
  ext i
  fin_cases i
  simp only [Matrix.mulVec, dotProduct, Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.mul_apply, Matrix.transpose_apply, Matrix.of_apply, Matrix.cons_val', Matrix.cons_val_zero, Matrix.cons_val_succ, Matrix.empty_val', Matrix.cons_val_fin_one, add_zero]
  norm_num
<|/tool|>
<|A|>x_hat=19/17<|/A|><|endoftext|>
```
```record
stage: 69.4
lane: stage69_least_squares_wide
seed: 5
source: sampler
tool: lean
kind: value
tokens: 232
---
Least Squares Optimization: compute the exact optimization atom for A=(0,6,6); b=(4,8,2).
<|tool|>lean
import Mathlib
theorem t (A : Matrix (Fin 3) (Fin 1) ℚ) (h1 : A = !![0; 6; 6]) : (A.transpose * A).mulVec ![5 / 6] = A.transpose.mulVec ![4, 8, 2] := by
  subst h1
  ext i
  fin_cases i
  simp only [Matrix.mulVec, dotProduct, Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.mul_apply, Matrix.transpose_apply, Matrix.of_apply, Matrix.cons_val', Matrix.cons_val_zero, Matrix.cons_val_succ, Matrix.empty_val', Matrix.cons_val_fin_one, add_zero]
  norm_num
<|/tool|>
<|A|>x_hat=5/6<|/A|><|endoftext|>
```
```record
stage: 69.4
lane: stage69_least_squares_signed
seed: 27
source: sampler
tool: lean
kind: value
tokens: 243
---
Resolve Least Squares Optimization over the stated finite symbolic data A=(−1,−2,−4); b=(−5,−2,7).
<|tool|>lean
import Mathlib
theorem t (A : Matrix (Fin 3) (Fin 1) ℚ) (h1 : A = !![-1; -2; -4]) : (A.transpose * A).mulVec ![-19 / 21] = A.transpose.mulVec ![-5, -2, 7] := by
  subst h1
  ext i
  fin_cases i
  simp only [Matrix.mulVec, dotProduct, Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.mul_apply, Matrix.transpose_apply, Matrix.of_apply, Matrix.cons_val', Matrix.cons_val_zero, Matrix.cons_val_succ, Matrix.empty_val', Matrix.cons_val_fin_one, add_zero]
  norm_num
<|/tool|>
<|A|>x_hat=−19/21<|/A|><|endoftext|>
```

**69.6.** The ridge minimizer of (w − y)² + λw² with λ > 0 is y/(1 + λ); the
proof compares L w with L u by `nlinarith`.

Largest admitted record of seeds 1-400: seed 121, 272 tokens

```lane
stage: 69.6
lane: stage69_regularization
tool: lean
kind: value
type: rational
read: w_star=$0 => $0
hole-type: ℝ
op: search('L=[(]w−y[)]²[+]lambda·w²; y=−?[0-9]+; lambda=[0-9]+[.:]', q) => ridge_argmin(n1, n2)
```

```record
stage: 69.6
lane: stage69_regularization
seed: 1
source: sampler
tool: lean
kind: value
tokens: 271
---
Regularization: compute the exact optimization atom for L=(w−y)²+lambda·w²; y=−1; lambda=1.
<|tool|>lean
import Mathlib
theorem t (L : ℝ → ℝ) (h1 : L = fun w : ℝ => (w - (-1)) ^ 2 + 1 * w ^ 2) : {w : ℝ | ∀ u : ℝ, L w ≤ L u} = {-1 / 2} := by
  subst h1
  ext w
  simp only [Set.mem_setOf_eq, Set.mem_singleton_iff]
  constructor
  · intro h2
    have h3 := h2 (-1 / 2)
    have h4 : (w + 1 / 2) ^ 2 = 0 := by nlinarith [sq_nonneg (w + 1 / 2)]
    have h5 := pow_eq_zero_iff two_ne_zero |>.1 h4
    linarith
  · rintro rfl u
    nlinarith [sq_nonneg (u + 1 / 2)]
<|/tool|>
<|A|>w_star=−1/2<|/A|><|endoftext|>
```
```record
stage: 69.6
lane: stage69_regularization
seed: 121
source: sampler
tool: lean
kind: value
tokens: 272
---
Resolve Regularization over the stated finite symbolic data L=(w−y)²+lambda·w²; y=−4; lambda=4.
<|tool|>lean
import Mathlib
theorem t (L : ℝ → ℝ) (h1 : L = fun w : ℝ => (w - (-4)) ^ 2 + 4 * w ^ 2) : {w : ℝ | ∀ u : ℝ, L w ≤ L u} = {-4 / 5} := by
  subst h1
  ext w
  simp only [Set.mem_setOf_eq, Set.mem_singleton_iff]
  constructor
  · intro h2
    have h3 := h2 (-4 / 5)
    have h4 : (w + 4 / 5) ^ 2 = 0 := by nlinarith [sq_nonneg (w + 4 / 5)]
    have h5 := pow_eq_zero_iff two_ne_zero |>.1 h4
    linarith
  · rintro rfl u
    nlinarith [sq_nonneg (u + 4 / 5)]
<|/tool|>
<|A|>w_star=−4/5<|/A|><|endoftext|>
```

**69.6.** The L1 minimizer of ½(w − z)² + λ|w| is the soft threshold
sign(z)·max(|z| − λ, 0); the proof splits on the sign of w.

Largest admitted record of seeds 1-400: seed 19, 366 tokens

```lane
stage: 69.6
lane: stage69_regularization_l1_negative stage69_regularization_l1_positive stage69_regularization_l1_zero
tool: lean
kind: value
type: rational
read: w_star=$0 => $0
hole-type: ℝ
op: search('L=1/2[(]w−z[)]²[+]lambda·[|]w[|]; z=−?[0-9]+; lambda=[0-9]+[.:]', q) => soft_threshold_argmin(n1, n2, n3, n4)
```

```record
stage: 69.6
lane: stage69_regularization_l1_negative
seed: 2
source: sampler
tool: lean
kind: value
tokens: 365
---
Regularization: compute the exact optimization atom for L=1/2(w−z)²+lambda·|w|; z=−7; lambda=1.
<|tool|>lean
import Mathlib
theorem t (L : ℝ → ℝ) (h1 : L = fun w : ℝ => 1 / 2 * (w - (-7)) ^ 2 + 1 * |w|) : {w : ℝ | ∀ u : ℝ, L w ≤ L u} = {-6} := by
  subst h1
  ext w
  simp only [Set.mem_setOf_eq, Set.mem_singleton_iff]
  constructor
  · intro h2
    have h3 := h2 (-6)
    rcases le_total 0 w with h4 | h4
    · rw [abs_of_nonneg h4] at h3
      norm_num at h3
      nlinarith [sq_nonneg (w + 6)]
    · rw [abs_of_nonpos h4] at h3
      norm_num at h3
      nlinarith [sq_nonneg (w + 6)]
  · rintro rfl u
    rcases le_total 0 u with h5 | h5
    · rw [abs_of_nonneg h5]
      norm_num
      nlinarith [sq_nonneg (u + 6)]
    · rw [abs_of_nonpos h5]
      norm_num
      nlinarith [sq_nonneg (u + 6)]
<|/tool|>
<|A|>w_star=−6<|/A|><|endoftext|>
```
```record
stage: 69.6
lane: stage69_regularization_l1_positive
seed: 6
source: sampler
tool: lean
kind: value
tokens: 359
---
Return the canonical Regularization value from L=1/2(w−z)²+lambda·|w|; z=6; lambda=1.
<|tool|>lean
import Mathlib
theorem t (L : ℝ → ℝ) (h1 : L = fun w : ℝ => 1 / 2 * (w - 6) ^ 2 + 1 * |w|) : {w : ℝ | ∀ u : ℝ, L w ≤ L u} = {5} := by
  subst h1
  ext w
  simp only [Set.mem_setOf_eq, Set.mem_singleton_iff]
  constructor
  · intro h2
    have h3 := h2 5
    rcases le_total 0 w with h4 | h4
    · rw [abs_of_nonneg h4] at h3
      norm_num at h3
      nlinarith [sq_nonneg (w - 5)]
    · rw [abs_of_nonpos h4] at h3
      norm_num at h3
      nlinarith [sq_nonneg (w - 5)]
  · rintro rfl u
    rcases le_total 0 u with h5 | h5
    · rw [abs_of_nonneg h5]
      norm_num
      nlinarith [sq_nonneg (u - 5)]
    · rw [abs_of_nonpos h5]
      norm_num
      nlinarith [sq_nonneg (u - 5)]
<|/tool|>
<|A|>w_star=5<|/A|><|endoftext|>
```
```record
stage: 69.6
lane: stage69_regularization_l1_zero
seed: 5
source: sampler
tool: lean
kind: value
tokens: 361
---
Compute Regularization; keep the arithmetic exact for L=1/2(w−z)²+lambda·|w|; z=2; lambda=6.
<|tool|>lean
import Mathlib
theorem t (L : ℝ → ℝ) (h1 : L = fun w : ℝ => 1 / 2 * (w - 2) ^ 2 + 6 * |w|) : {w : ℝ | ∀ u : ℝ, L w ≤ L u} = {0} := by
  subst h1
  ext w
  simp only [Set.mem_setOf_eq, Set.mem_singleton_iff]
  constructor
  · intro h2
    have h3 := h2 0
    rcases le_total 0 w with h4 | h4
    · rw [abs_of_nonneg h4] at h3
      norm_num at h3
      nlinarith [sq_nonneg (w - 0)]
    · rw [abs_of_nonpos h4] at h3
      norm_num at h3
      nlinarith [sq_nonneg (w - 0)]
  · rintro rfl u
    rcases le_total 0 u with h5 | h5
    · rw [abs_of_nonneg h5]
      norm_num
      nlinarith [sq_nonneg (u - 0)]
    · rw [abs_of_nonpos h5]
      norm_num
      nlinarith [sq_nonneg (u - 0)]
<|/tool|>
<|A|>w_star=0<|/A|><|endoftext|>
```
```record
stage: 69.6
lane: stage69_regularization_l1_negative
seed: 19
source: sampler
tool: lean
kind: value
tokens: 366
---
Resolve Regularization over the stated finite symbolic data L=1/2(w−z)²+lambda·|w|; z=−6; lambda=5.
<|tool|>lean
import Mathlib
theorem t (L : ℝ → ℝ) (h1 : L = fun w : ℝ => 1 / 2 * (w - (-6)) ^ 2 + 5 * |w|) : {w : ℝ | ∀ u : ℝ, L w ≤ L u} = {-1} := by
  subst h1
  ext w
  simp only [Set.mem_setOf_eq, Set.mem_singleton_iff]
  constructor
  · intro h2
    have h3 := h2 (-1)
    rcases le_total 0 w with h4 | h4
    · rw [abs_of_nonneg h4] at h3
      norm_num at h3
      nlinarith [sq_nonneg (w + 1)]
    · rw [abs_of_nonpos h4] at h3
      norm_num at h3
      nlinarith [sq_nonneg (w + 1)]
  · rintro rfl u
    rcases le_total 0 u with h5 | h5
    · rw [abs_of_nonneg h5]
      norm_num
      nlinarith [sq_nonneg (u + 1)]
    · rw [abs_of_nonpos h5]
      norm_num
      nlinarith [sq_nonneg (u + 1)]
<|/tool|>
<|A|>w_star=−1<|/A|><|endoftext|>
```

**70.1.** The Bellman backup of one state: V is the max of the action values
(the min under `mode=min`) and a* is every action that attains it. The
`mode=min` line comes first, so a cost question never reaches the max op.

Largest admitted record of seeds 1-400: seed 116, 100 tokens

```lane
stage: 70.1
lane: stage70_bellman stage70_bellman_min_cost stage70_bellman_negative_reward stage70_bellman_tie
tool: python
type: record
read: V=$0,a*={$1} => ($0, [$1])
op: search('mode=min; Q[(]a[)]=−?[0-9]+; Q[(]b[)]=−?[0-9]+[.:]', q) => bellman_backup_ab_min(n1, n2)
op: search('Q[(]a[)]=−?[0-9]+; Q[(]b[)]=−?[0-9]+[.:]', q) => bellman_backup_ab_max(n1, n2)
```

```record
stage: 70.1
lane: stage70_bellman
seed: 1
source: sampler
tool: python
kind: value
tokens: 84
---
Bellman Recurrence: compute the exact optimization atom for Q(a)=−6; Q(b)=0.
<|tool|>python
V = max(-6, 0)
print((V, sorted(k for k, q in (('a', -6), ('b', 0)) if q == V)))
<|/tool|>
<|A|>V=0,a*={b}<|/A|><|endoftext|>
```
```record
stage: 70.1
lane: stage70_bellman_min_cost
seed: 5
source: sampler
tool: python
kind: value
tokens: 97
---
Bellman Recurrence ledger with mode=min; Q(a)=8; Q(b)=−8: give the exact answer.
<|tool|>python
Q = {'a': 8, 'b': -8}
V = min(Q[k] for k in Q)
print((V, sorted(k for k in Q if Q[k] == V)))
<|/tool|>
<|A|>V=−8,a*={b}<|/A|><|endoftext|>
```
```record
stage: 70.1
lane: stage70_bellman_negative_reward
seed: 10
source: sampler
tool: python
kind: value
tokens: 86
---
Bellman Recurrence ledger with Q(a)=−8; Q(b)=−2: give the exact answer.
<|tool|>python
V = max(-8, -2)
print((V, sorted(k for k, q in (('a', -8), ('b', -2)) if q == V)))
<|/tool|>
<|A|>V=−2,a*={b}<|/A|><|endoftext|>
```
```record
stage: 70.1
lane: stage70_bellman_tie
seed: 2
source: sampler
tool: python
kind: value
tokens: 85
---
Use exact rational arithmetic for Bellman Recurrence; data Q(a)=3; Q(b)=3.
<|tool|>python
V = max(3, 3)
print((V, sorted(k for k, q in (('a', 3), ('b', 3)) if q == V)))
<|/tool|>
<|A|>V=3,a*={a,b}<|/A|><|endoftext|>
```
```record
stage: 70.1
lane: stage70_bellman_tie
seed: 116
source: sampler
tool: python
kind: value
tokens: 100
---
Compute Bellman Recurrence; keep the arithmetic exact for mode=min; Q(a)=−5; Q(b)=−5.
<|tool|>python
Q = {'a': -5, 'b': -5}
V = min(Q[k] for k in Q)
print((V, sorted(k for k in Q if Q[k] == V)))
<|/tool|>
<|A|>V=−5,a*={a,b}<|/A|><|endoftext|>
```

**70.2.** V = r + γ · E[V_next] over the transition counts P = (n₁, …)/d.
One op line per number of next states and per form of γ (an integer, or a
fraction p/q, two numbers). One state writes `P=(1)/1; V_next=(v)`, which
the reader reads as numbers, not structures. A draw with γ = 0 is dropped
(`degenerate:`): V is then r, a copy.

Largest admitted record of seeds 1-400: seed 210, 125 tokens

```lane
stage: 70.2
lane: stage70_policy_evaluation stage70_policy_evaluation_deterministic stage70_policy_evaluation_negative_reward
tool: python
type: rational
read: V_pi=$0 => $0
degenerate: search('gamma=0;', q)
op: search('r=−?[0-9]+; gamma=[0-9]+; P=[(][0-9]+[)]/[0-9]+; V_next=[(]−?[0-9]+[)][.:]', q) => policy_value_i(n1, n2, n3, n4, n5)
op: search('r=−?[0-9]+; gamma=[0-9]+/[0-9]+; P=[(][0-9]+[)]/[0-9]+; V_next=[(]−?[0-9]+[)][.:]', q) => policy_value_f(n1, n2, n3, n4, n5, n6)
op: search('r=−?[0-9]+; gamma=[0-9]+; P=[(][0-9]+,[0-9]+[)]/[0-9]+; V_next=[(]−?[0-9]+,−?[0-9]+[)][.:]', q) => policy_value_i(n1, n2, d1, n5, d2)
op: search('r=−?[0-9]+; gamma=[0-9]+/[0-9]+; P=[(][0-9]+,[0-9]+[)]/[0-9]+; V_next=[(]−?[0-9]+,−?[0-9]+[)][.:]', q) => policy_value_f(n1, n2, n3, d1, n6, d2)
op: search('r=−?[0-9]+; gamma=[0-9]+; P=[(][0-9]+,[0-9]+,[0-9]+[)]/[0-9]+; V_next=[(]−?[0-9]+,−?[0-9]+,−?[0-9]+[)][.:]', q) => policy_value_i(n1, n2, d1, n6, d2)
op: search('r=−?[0-9]+; gamma=[0-9]+/[0-9]+; P=[(][0-9]+,[0-9]+,[0-9]+[)]/[0-9]+; V_next=[(]−?[0-9]+,−?[0-9]+,−?[0-9]+[)][.:]', q) => policy_value_f(n1, n2, n3, d1, n7, d2)
```

```record
stage: 70.2
lane: stage70_policy_evaluation
seed: 11
source: sampler
tool: python
kind: value
tokens: 113
---
Use exact rational arithmetic for Policy Evaluation Tiny MDP; data r=0; gamma=1/4; P=(3,2,1)/6; V_next=(8,5,5).
<|tool|>python
from fractions import Fraction
print(Fraction(1, 4) * Fraction(sum(n * v for n, v in zip((3, 2, 1), (8, 5, 5))), 6))
<|/tool|>
<|A|>V_pi=13/8<|/A|><|endoftext|>
```
```record
stage: 70.2
lane: stage70_policy_evaluation_deterministic
seed: 2
source: sampler
tool: python
kind: value
tokens: 98
---
Compute Policy Evaluation Tiny MDP; keep the arithmetic exact for r=−4; gamma=1/3; P=(1)/1; V_next=(−7).
<|tool|>python
from fractions import Fraction
print(-4 + Fraction(1, 3) * Fraction(sum(n * v for n, v in zip((1,), (-7,))), 1))
<|/tool|>
<|A|>V_pi=−19/3<|/A|><|endoftext|>
```
```record
stage: 70.2
lane: stage70_policy_evaluation_negative_reward
seed: 3
source: sampler
tool: python
kind: value
tokens: 105
---
Policy Evaluation Tiny MDP: compute the exact optimization atom for r=−2; gamma=1/3; P=(3,3)/6; V_next=(9,8).
<|tool|>python
from fractions import Fraction
print(-2 + Fraction(1, 3) * sum(Fraction(n, 6) * v for n, v in zip((3, 3), (9, 8))))
<|/tool|>
<|A|>V_pi=5/6<|/A|><|endoftext|>
```
```record
stage: 70.2
lane: stage70_policy_evaluation_negative_reward
seed: 210
source: sampler
tool: python
kind: value
tokens: 125
---
Policy Evaluation Tiny MDP: compute the exact optimization atom for r=−6; gamma=3/4; P=(0,1,3)/4; V_next=(−9,3,−4).
<|tool|>python
import sympy
print(-6 + sympy.Rational(3, 4) * sympy.Rational(sum(n * v for n, v in zip((0, 1, 3), (-9, 3, -4))), 4))
<|/tool|>
<|A|>V_pi=−123/16<|/A|><|endoftext|>
```

**70.5.** The root (max) picks the move whose reply (min over its leaves) is
greatest; the answer is that value and every move that attains it.

Largest admitted record of seeds 1-400: seed 56, 110 tokens

```lane
stage: 70.5
lane: stage70_minimax stage70_minimax_negative stage70_minimax_prune_bound stage70_minimax_tie
tool: python
type: record
read: value=$0,move={$1} => ($0, [$1])
op: search('L=[(]−?[0-9]+,−?[0-9]+[)]; R=[(]−?[0-9]+,−?[0-9]+[)][.:]', q) => minimax_two_moves(d1, d2)
```

```record
stage: 70.5
lane: stage70_minimax
seed: 1
source: sampler
tool: python
kind: value
tokens: 105
---
Minimax Optimization ledger with L=(0,1); R=(−6,−2): give the exact answer.
<|tool|>python
L = (0, 1)
R = (-6, -2)
value = max(min(L), min(R))
print((value, sorted(m for m, leaves in (('L', L), ('R', R)) if min(leaves) == value)))
<|/tool|>
<|A|>value=0,move={L}<|/A|><|endoftext|>
```
```record
stage: 70.5
lane: stage70_minimax_negative
seed: 23
source: sampler
tool: python
kind: value
tokens: 108
---
Resolve Minimax Optimization over the stated finite symbolic data L=(−8,−3); R=(−6,−3).
<|tool|>python
L = (-8, -3)
R = (-6, -3)
value = max(min(L), min(R))
print((value, sorted(m for m, leaves in (('L', L), ('R', R)) if min(leaves) == value)))
<|/tool|>
<|A|>value=−6,move={R}<|/A|><|endoftext|>
```
```record
stage: 70.5
lane: stage70_minimax_prune_bound
seed: 4
source: sampler
tool: python
kind: value
tokens: 100
---
Minimax Optimization: compute the exact optimization atom for L=(1,5); R=(−5,−1).
<|tool|>python
reply = {'L': min((1, 5)), 'R': min((-5, -1))}
value = max(reply[m] for m in reply)
print((value, sorted(m for m in reply if reply[m] == value)))
<|/tool|>
<|A|>value=1,move={L}<|/A|><|endoftext|>
```
```record
stage: 70.5
lane: stage70_minimax_tie
seed: 5
source: sampler
tool: python
kind: value
tokens: 107
---
Compute Minimax Optimization; keep the arithmetic exact for L=(−2,3); R=(−2,0).
<|tool|>python
L = (-2, 3)
R = (-2, 0)
value = max(min(L), min(R))
print((value, sorted(m for m, leaves in (('L', L), ('R', R)) if min(leaves) == value)))
<|/tool|>
<|A|>value=−2,move={L,R}<|/A|><|endoftext|>
```
```record
stage: 70.5
lane: stage70_minimax_tie
seed: 56
source: sampler
tool: python
kind: value
tokens: 110
---
Resolve Minimax Optimization over the stated finite symbolic data L=(−6,−3); R=(−6,−1).
<|tool|>python
L = (-6, -3)
R = (-6, -1)
value = max(min(L), min(R))
print((value, sorted(m for m, leaves in (('L', L), ('R', R)) if min(leaves) == value)))
<|/tool|>
<|A|>value=−6,move={L,R}<|/A|><|endoftext|>
```

**70.6.** The Bellman backup of 70.1 with the actions train and wait.

Largest admitted record of seeds 1-400: seed 22, 95 tokens

```lane
stage: 70.6
lane: stage70_sequential_assembly stage70_sequential_assembly_negative stage70_sequential_assembly_tie
tool: python
type: record
read: V=$0,a*={$1} => ($0, [$1])
op: search('Q[(]train[)]=−?[0-9]+; Q[(]wait[)]=−?[0-9]+[.:]', q) => bellman_backup_train_wait(n1, n2)
```

```record
stage: 70.6
lane: stage70_sequential_assembly
seed: 1
source: sampler
tool: python
kind: value
tokens: 90
---
Sequential Optimization Assembly: compute the exact optimization atom for Q(train)=−6; Q(wait)=0.
<|tool|>python
Q = {'train': -6, 'wait': 0}
V = max(Q[k] for k in Q)
print((V, sorted(k for k in Q if Q[k] == V)))
<|/tool|>
<|A|>V=0,a*={wait}<|/A|><|endoftext|>
```
```record
stage: 70.6
lane: stage70_sequential_assembly_negative
seed: 2
source: sampler
tool: python
kind: value
tokens: 92
---
Sequential Optimization Assembly: compute the exact optimization atom for Q(train)=−7; Q(wait)=−6.
<|tool|>python
Q = {'train': -7, 'wait': -6}
V = max(Q[k] for k in Q)
print((V, sorted(k for k in Q if Q[k] == V)))
<|/tool|>
<|A|>V=−6,a*={wait}<|/A|><|endoftext|>
```
```record
stage: 70.6
lane: stage70_sequential_assembly_tie
seed: 4
source: sampler
tool: python
kind: value
tokens: 83
---
Sequential Optimization Assembly ledger with Q(train)=0; Q(wait)=0: give the exact answer.
<|tool|>python
V = max(0, 0)
print((V, sorted(k for k, q in (('train', 0), ('wait', 0)) if q == V)))
<|/tool|>
<|A|>V=0,a*={train,wait}<|/A|><|endoftext|>
```
```record
stage: 70.6
lane: stage70_sequential_assembly_tie
seed: 22
source: sampler
tool: python
kind: value
tokens: 95
---
Resolve Sequential Optimization Assembly over the stated finite symbolic data Q(train)=−6; Q(wait)=−6.
<|tool|>python
Q = {'train': -6, 'wait': -6}
V = max(Q[k] for k in Q)
print((V, sorted(k for k in Q if Q[k] == V)))
<|/tool|>
<|A|>V=−6,a*={train,wait}<|/A|><|endoftext|>
```

## 4. None lanes

- **Labels.** 69.2 flat_cubic and zero_hessian (`rejected:H_0=0`), 69.3
  singular, 69.4 rank_zero, 69.5 log_zero and 70.2 invalid_probability
  answer a reject label on every draw; 69.3 isotropic (`kappa=1`), 69.5
  perfect (`grad=0,CE=0`), 70.4 capacity_zero (`opt=0`) and 70.6 terminal
  (`V=0,a*={}`) answer one constant. No template states the label.
- **Copies.** 69.1 one_step (x₁ = h), 69.1 zero_step (x₁ = x₀), 69.6
  zero_lambda (w* = y) and 70.2 zero_gamma (V = r) answer a number the
  question writes, on every draw. The lane is a function of the question's
  numbers (η = 1/(2a), η = 0, λ = 0, γ = 0), so leaving it out conditions on
  nothing the question hides.
- **Fields the question does not ask for.** 69.5 (`grad=…,CE=…`), 69.7
  (`w_1=…,J_1=…`) and 70.3 (`pi_new=…,A=…`) answer two quantities; the
  question names a stage title and data and asks for neither. 69.5 also
  states no log base.
- **Unstated conventions.** 70.4 writes `items=(1,3),(1,12)` and does not say
  which number is the weight or whether an item repeats (measured: reading
  (v, w) changes the answer on 294/400 draws; allowing repeats on 195/400).

## 5. Contract check

- 69.6 l1_zero answers `w_star=0` on every draw of its lane. The lane is the
  draws with abs(z) ≤ λ, a fact of the question's numbers, and the 0 is the
  soft threshold's value there; the lane block also holds l1_negative and
  l1_positive (answers −8..8 over the block). The record teaches the gate
  abs(z) ≤ λ, which is the stage's lesson. The gate report lists it.
- 70.1 bellman_tie (16 instances) and 70.6 sequential_assembly_tie (13
  instances) draw few instances; each one is a real tie of the two action
  values.
- Leak check (every answer value is a number of the question): 70.1, 70.5
  and 70.6 on every draw. The answer is the best of the values the question
  lists (a Q value, or a leaf), with the actions that attain it: a selection
  that needs a comparison, as 26.1's min(S), not a copy of a given that
  decides it. The modal answer share stays at or below 24%.
- Trace shape: each op line's `search(...)` predicate pins one question
  shape and one form of each number, so the question fixes the statement or
  the program's shape; the draw key picks one of the op's emitters.
- Frames: every band 69-70 frame names the stage (`Gradient Descent
  Updates`, `Bellman Recurrence`) and asks for "the exact optimization atom"
  or "the exact answer", never the quantity. The records accept the frames
  where the stage title and the data fix one quantity (x₁, κ, x̂, w*, V, the
  minimax value with its moves); the report lists the frames for the repair
  queue.

## 6. Conventions

- A set of action names prints through `sorted` (a list); the `read:` line
  maps the DSL's `{a,b}` to that list.
- 70.2 prints a `Fraction` or a sympy `Rational`, which print alike (`13/8`).
- 69.1 and 69.2: `x_0` is the start, so its subscript 0 is wording.

## 7. Open questions for the maintainer

- 69.6 l1_zero: keep as a record (its 0 is the soft-threshold gate), or none?
- The band 69-70 frames do not name the asked quantity: accept the stage
  title as the request, as here, or ask for new frames?

## 8. Not verified

- The admission numbers and the lint result are in the W-OPT67 gate file.
- The kernel check covers the admitted draws of seeds 1-400 only.
