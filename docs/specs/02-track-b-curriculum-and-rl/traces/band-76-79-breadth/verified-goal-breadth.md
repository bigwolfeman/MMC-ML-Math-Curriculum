# Trace family: verified_goal breadth (bands 76-79: dynamics, numerical methods, information and learning, modeling)

Status: written to [STYLE.md](../STYLE.md) v3.0 (2026-11-06, W-VB76); the `lint_records.py` result is in the W-VB76 gate file.

Spec: [Spec 02](../../../02-track-b-curriculum-and-rl.md). Contract: [STYLE.md](../STYLE.md). Author: W-VB76 (Spec 03 stage building, T-703). Date: 2026-11-06. Measured at `06e6f2e` (working tree), SmolLM2-135M tokenizer, seeds 1-400, difficulty 1.0.

Op lanes: migrated

Every lane block of this file is an op lane (STYLE v3.0 §8.5). The new Lean ops are in `ops/lean_breadth_b.py`, the
new Python ops in `ops/breadth_b.py` (registered by one import line in `ops/compile.py`). One lane reuses an op of
another module because the concept and its statement are the same (STYLE §5.6): the entropy line of 78.10 uses
`entropy_bits` (`lean_linalg.py`, band 37). The cross-entropy line of 78.10 is a new op, `b78_cross_entropy_bits`:
band 37's `cross_entropy_bits` states −log₂ p(label) for one label index, not H(p, q) = −Σ pᵢ log₂ qᵢ of two
distributions. Each new op computes the value or verdict from the question's numbers and refuses a guess that is
not it (`value_disagrees`) or that names another outcome (`verdict_disagrees`). An op also refuses numbers that are
not an instance of the object it states (`op_arg_type`): an equilibrium that is not a root of g, p(x₀) ≠ 0 where the
question states p(x₀)=0, a map with a = 1, a p or q that is not a distribution, a likelihood tie, a quadrature
interval that is not the domain the prose states.

Each band has two generators. `verified_goal_breadth` writes the old stages (76.1-76.8, 77.1-77.8, 78.1-78.9,
79.1-79.8): one generated frame per draw, "{verb} the {task} {prep} {data}" (`Compute the certified result from the
ledger setup kx=mg: 5*x = 3/2*10 in equilibrium/balance.`). `verified_goal_siblings_*` writes the sibling stages
(76.9-76.16, 77.9-77.15, 78.10-78.19, 79.9-79.16): one or a few templates that state the object and ask for the
quantity by name (`At equilibrium, k·x=mg with k=5 and mg=15. Find x.`). The siblings draw the same instance family
as their old stage; the records are on the siblings.

## 1. Substages covered

| id | name | tool | question (seed 1) | answer (seed 1) | what the record states |
|---|---|---|---|---|---|
| 76.1 | Separable ODEs | none | Close the separable odes instance by certifying y'=p'(x)y, p coeffs=0,-3,-3, C=1, x0=-1 as the domain input. | `dy=3` | §4 |
| 76.2 | Integrating Factor Lite | none | Close the integrating factor lite ledger by certifying y'+(-2)y=r(x), q coeffs=-3,0,3, C=1, x0=0 as the predicate input. | `y0=-2` | §4 |
| 76.3 | Recurrence Fixed Points | none | For recurrence fixed points, validate the construction data x_(n+1)=(1/3)x_n+(5), x0=-3. | `L=15/2` | §4 |
| 76.4 | Stability Signs/Eigenvalues | none | Use exact finite checks on the branch case g coeffs=12,2,-2, equilibria=-2,3, eigs=-1,1;0,1 to close stability signs/eigenvalues. | `classes=unstable,stable;sys=unstable` | §4 |
| 76.5 | Phase Lines | none | Phase Lines. Given the boundary data phase line g coeffs=9,-3,-5,-1, equilibria=-3,1, return the certified conclusion. | `classes=inconclusive,stable` | §4 |
| 76.6 | Matrix Recurrences | none | Matrix Recurrences. Given the domain instance M=-2,0;0,1, t=2, x0=0,3, return the certified conclusion. | `xt=0,3` | §4 |
| 76.7 | Logistic Toy Cases | none | Return the verifier-owned result for the table logistic toy cases instance logistic r=1/2, K=26, P0=17. | `C=9/17` | §4 |
| 76.8 | Dynamical Assembly | none | Check the ratio case flow g coeffs=2,1,-1; map x_(n+1)=(3/2)x_n+(-2), x0=4 before answering the dynamical assembly instance. | `L=4;classes=unstable,stable` | §4 |
| 76.9 | Separable ODE Slope Asked | Lean | y=C·e^p(x) solves y'=p'(x)y. p has coefficients (ascending powers) 0,-3,-3, with p(-1)=0. Given C=1, x0=-1. Find y'(x0). | `3` | `deriv (fun x : ℝ => C * Real.exp (p x)) x₀ = ?1`, p a binder with `p x₀ = 0` |
| 76.10 | Linear ODE Initial Value Asked | none | y satisfies y'+(-2)y=r(x), where r=q′+(-2)q for q with coefficients (ascending powers) -3,0,3, plus a homogeneous term C·e^(-(-2)x) with C=1. Given b=-2, q coeffs=-3,0,3, C=1. Find y(0). | `−2` | §4 |
| 76.11 | Recurrence Fixed Point Asked | Lean | A recurrence is x_(n+1)=(1/3)x_n+(5), with x_0=-3. It has a fixed point x* satisfying x*=(1/3)x*+(5) (independent of x0). Find x*. | `15/2` | `∀ n : ℕ, x n - ?1 = a ^ n * (x₀ - ?1)` for the stated recurrence |
| 76.12 | Stability Classes and System Verdict Asked | none | A 1-D flow x'=g(x) has g with coefficients (ascending powers) 12,2,-2 and equilibria -2,3 (g(equilibrium)=0). Classify each equilibrium, in the order given, as stable, unstable or inconclusive by the sign of g' there. Separately, a linear system has eigenvalues -1,1;0,1 (each real, or [re_num,re_den,im_num,im_den] complex). Decide whether the system is asymptotically stable (every eigenvalue has negative real part); answer stable or unstable. | `unstable, stable, unstable` | §4 |
| 76.13 | Phase-Line Class List Asked | Lean | A 1-D flow x'=g(x) has g with coefficients (ascending powers) 9,-3,-5,-1 and equilibria -3,1 (g(equilibrium)=0; a repeated equilibrium is listed once). Classify each, in the order given, as stable, unstable or inconclusive by the sign of g' there (inconclusive when g'=0, which also means the equilibrium is repeated). | `inconclusive, stable` | `deriv g e₁ = 0 ∧ deriv g e₂ < 0` (the class pattern), g a binder |
| 76.14 | Matrix Recurrence State Asked | Lean | A 2-vector evolves by x_(k+1)=M·x_k with M=-2,0;0,1 (rows), x_0=(0,3). Find x_2 as a list [first, second]. | `[0, 3]` | `x t = ![?1, ?2]` for `x (k + 1) = M.mulVec (x k)` |
| 76.15 | Logistic Constant Asked | Lean | A population follows P(t)=K/(1+C·e^(-rt)) with r=1/2, K=26, P(0)=17. Find C. | `9/17` | `(fun t : ℝ => K / (1 + ?1 * Real.exp (-(r * t)))) 0 = P₀` |
| 76.16 | Dynamical Assembly Asked | Lean | A flow x'=g(x) has g with coefficients (ascending powers) 2,1,-1 and equilibria -1,2 (g(equilibrium)=0). A separate map is x_(n+1)=(3/2)x_n+(-2), with x_0=4 and fixed point x* satisfying x*=(3/2)x*+(-2) (independent of x0). Find the map's fixed point x*, and classify each of the flow's equilibria, in the order given, as stable, unstable or inconclusive by the sign of g' there. | `4, unstable, stable` | the 76.13 signs `∧` the 76.11 closed form |
| 77.1 | Rounding and Sig Figs | none | Compute the certified result from the construction case round_half_up(17.14175, dp=0) in rounding and sig figs. | `17` | §4 |
| 77.2 | Error Propagation | none | Compute the certified result from the edge record \|dA\|=1/20, f(x)=0 in error propagation. | `rel_undefined` | §4 |
| 77.3 | Bisection Invariants | none | Compute the certified result from the count ledger f=x^2-12 on [2,4], 2 halvings in bisection invariants. | `bracket=3..7/2` | §4 |
| 77.4 | Newton Root Step | none | Check the ratio data f=x^2-6, x0=-5/2 before answering the newton root step instance. | `x1=-49/20` | §4 |
| 77.5 | Trapezoid/Midpoint | none | Check the branch instance midpoint n=2 for f(x)=1-2x on [-1,0] before answering the trapezoid/midpoint instance. | `I=2` | §4 |
| 77.6 | Finite Differences | none | Compute the certified result from the certificate configuration quotient for f(x)=4-3x at x=0, h=0 in finite differences. | `undefined` | §4 |
| 77.7 | Condition Number Lite | none | Return the verifier-owned result for the boundary condition number lite case kappa=\|x*f'/f\| for f(x)=(x+3)(x+4) at x=-3. | `undefined` | §4 |
| 77.8 | Approximation Assembly | none | Resolve the ratio approximation assembly ledger for sqrt(12) from [1,4], 1 halving, Newton x0=4, tol 1. | `x1=7/2` | §4 |
| 77.9 | Relative Error Definedness Asked | Python | Let f satisfy f'(x)=−5 and \|Δx\|≤1/100 near x, with \|Δy\|≤\|f'(x)\|·\|Δx\| by the first-order bound. Given f(x)=0, decide whether the relative error ρ=\|Δy\|/\|f(x)\| is defined. If defined, give ρ; if not, give rel_undefined. | `rel_undefined` | Python: `abs(f′) * dx / abs(fx)` as one `Fraction` or `sympy.Rational` |
| 77.10 | Bisection Sign-Change Asked | none | Let f(x)=x²−12 on [2,4]. Attempt 2 halvings of the bisection method. Decide whether the starting bracket has a sign change. If it does, give the resulting bracket (a, b); if not, give no_sign_change. | `sign_change, bracket=(3, 7/2)` | §4 |
| 77.11 | Newton Step Asked | Lean | Let f(x)=x²−6, x₀=−5/2. Decide whether f′(x₀)=0. If so, give zero_derivative; if not, give the one Newton step x₁. | `regular, x1=−49/20` | `deriv f x₀ ≠ 0 ∧ x₀ - f x₀ / deriv f x₀ = ?1`, or `deriv f x₀ = 0` |
| 77.12 | Quadrature Value Asked | Python | Let f(x)=1-2x on [−1,0]. Use the midpoint rule with n=2 subintervals to find ∫f dx. | `2` | Python: the composite midpoint or trapezoid sum with `.subs` |
| 77.13 | Finite Difference Asked | none | Let f have coefficients (ascending degree) c₀=4, c₁=−3, c₂=0, c₃=0, x=0, h=0. Decide whether the difference quotient Δf/h is defined. If not, give undefined; if so, give D. | `undefined` | §4 |
| 77.14 | Condition Number Asked | Lean | Let f have coefficients (ascending degree) c₀=12, c₁=7, c₂=1, c₃=0, x=−3. Decide whether the condition number κ=\|x·f′(x)/f(x)\| is defined. If not, give undefined; if so, give κ. | `undefined` | `f x ≠ 0 ∧ \|x * deriv f x / f x\| = ?1`, or `f x = 0` |
| 77.15 | Approximation Assembly Estimate Asked | none | Approximate sqrt(12) starting from the bracket [1,4]. Take 1 bisection halving, then 1 Newton step from x₀=4, and check the result against tolerance tol=1. Find the Newton estimate x₁. | `7/2` | §4 |
| 78.1 | Entropy/CE/KL/JS | none | Audit entropy/ce/kl/js with the witness setup: H(1/8,1/8,1/8,1/8,1/2). Give the exact answer. | `H=2` | §4 |
| 78.2 | Mutual Information Tables | none | Use the branch facts in P=[0,1/2;1/6,1/3] to answer the mutual information tables setup. | `dyadic=1/6` | §4 |
| 78.3 | Maximum Likelihood | none | Compute the certified result from the domain data k=6, n=6, theta=[1/5,2/5,3/5,4/5] in maximum likelihood. | `theta=4/5` | §4 |
| 78.4 | Bias-Variance | none | For bias-variance, validate the construction data theta=1, T on [-1,2] with P=[1/3,2/3]. | `mse=2` | §4 |
| 78.5 | Regularized Risk | none | Use exact finite checks on the ratio instance lam=1/4, models (loss,\|w\|^2)=[(4,7),(7,6)] to close regularized risk. | `model=0` | §4 |
| 78.6 | Logistic Gradient Atoms | none | Use the boundary facts in w=[-3, 1], x=[-3, 4], b=2: grad ratio -3:4 to answer the logistic gradient atoms record. | `z=15` | §4 |
| 78.7 | Calibration/Scoring | none | Return the verifier-owned result for the boundary calibration/scoring data forecasts (p,y)=[(2/5,1);(3/4,0)]. | `brier=369/800` | §4 |
| 78.8 | VC Dimension Lite | none | Read the edge record H={x>=t}; S=-3; +0 and give the certified vc dimension lite answer. | `VC=1` | §4 |
| 78.9 | Info/Learning Assembly | none | Resolve the boundary info/learning assembly case for p=(1/2,1/2), k=2, n=2, theta=[1/4,2/7,1/2]. | `H=1;theta=1/2` | §4 |
| 78.10 | Entropy or Cross-Entropy Asked | Lean | Let p=(1/8,1/8,1/8,1/8,1/2) be a probability distribution over dyadic probabilities. Find its entropy H(p)=Σp_i·(−log₂p_i). | `2` | `-∑ i, p i * Real.logb 2 (q i) = ?1` (or band 37's entropy statement) |
| 78.11 | KL Divergence Finiteness Asked | Python | Let p have p₀=4/7, p₁=2/7, p₂=1/7 and q have q₀=1/2, q₁=1/2, q₂=0 (probability distributions). Decide whether the KL divergence D(p‖q)=Σp_i·log₂(p_i/q_i) is finite. Answer finite or infinite. | `infinite` | Python: `any(p_i > 0 and q_i == 0 …)` or `all(q_i > 0 … if p_i > 0)` |
| 78.12 | Dyadic Mutual Information Asked (New Instance) | none | Let X,Y over {0..1} be a bijection (Y=σ(X)) with P(X=i,Y=j)=p at each (i,j,p)=[(0,0,1/2),(1,1,1/2)] and 0 elsewhere. Find the mutual information I(X;Y). | `1` | §4 |
| 78.13 | MLE Argmax Index Asked | Python | A coin shows k=6 heads in n=6 tosses. Candidates 0..3 are θ∈[1/5,2/5,3/5,4/5] in order. Find the index of the θ that maximises the likelihood L(θ)=θ^k(1−θ)^(n−k). | `3` | Python: the likelihoods keyed by index, `max(L, key=L.get)` |
| 78.14 | Bias-Variance MSE Asked | Python | An estimator T targets θ=1 and takes value x with probability P(x) over the pairs (x,P): (−1,1/3), (2,2/3). Find its mean squared error MSE=E[(T−θ)²]. | `2` | Python: Σ P(x)(x − θ)², or Var(T) + (E[T] − θ)² |
| 78.15 | Regularized Risk Argmin Asked | Python | Models 0..1 have (loss,‖w‖²)=[(4,7), (7,6)]. With λ=1/4, find the index of the model minimising J=loss+λ·‖w‖². | `0` | Python: the objectives keyed by index, `min(J, key=J.get)` |
| 78.16 | Logistic Pre-Activation Asked | Python | Let w=[−3,1], x=[−3,4], b=2. Find the pre-activation z=w·x+b. | `15` | Python: `sum(wi * xi …) + b` or `sympy.Matrix(w).dot(x) + b` |
| 78.17 | Brier Score Asked | Python | A forecaster gives probability p and observes outcome y∈{0,1} on (p,y)=[(2/5,1);(3/4,0)]. Find the Brier score B=Σ(p_j−y_j)²/N. | `369/800` | Python: `Fraction(Σ(p − y)², len)` |
| 78.18 | VC Dimension Asked | none | For the threshold class H={x: x≥t}, sample points −3,0, with the labelings witnessed by [−3]→[1]; [−1]→[0]. Find the VC dimension VC(H). | `1` | §4 |
| 78.19 | Entropy and MLE Assembly Asked | none | Let p=(1/2,1/2) (dyadic). Find H(p). Also θ∈[1/4,2/7,1/2] (index 0..2), k=2 heads in n=2 tosses. Find the index maximising L(θ)=θ^k(1−θ)^(n−k). | `H=1, i=2` | §4 |
| 79.1 | Units and Consistency | none | Use the boundary facts in flow+flow; area*length to answer the units and consistency instance. | `consistent` | §4 |
| 79.2 | Rate/Flow/Scale Laws | none | Validate the rate/flow/scale laws ledger gate from x->3/10x, Q~x^-4; return the exact result. | `scale=10000/81` | §4 |
| 79.3 | Nondimensionalization | none | Nondimensionalization. Given the construction configuration phi + omega, [phi]=[0,0,0,-1], [omega]=[0,1,0,0], return the certified conclusion. | `not_dimensionless` | §4 |
| 79.4 | Conservation Equations | none | Audit conservation equations with the handoff object: dS/dt = 3/2 - 1/2*1. Give the exact answer. | `net=1` | §4 |
| 79.5 | Equilibrium/Balance | none | Compute the certified result from the ledger setup kx=mg: 5*x = 3/2*10 in equilibrium/balance. | `x=3` | §4 |
| 79.6 | Parameter Sensitivity | none | Resolve the object parameter sensitivity instance for exponents [2, -3], shifts ['-1/100', '-1/25']. | `delta=1/10` | §4 |
| 79.7 | Model Selection | none | For model selection, validate the construction data (r,I)=[(5,12/5),(1,60),(3,20/3)]; predict r=2. | `I=15` | §4 |
| 79.8 | Modeling Assembly | none | Modeling Assembly. Given the branch record dS/dt=4-1/2*2; acceleration*acceleration^-1; exponents [2, 2], shifts ['3/100', '1/50']; x->2x, Q~x^2, return the certified conclusion. | `net=3;scale=4` | §4 |
| 79.9 | Dimensional Consistency Asked | none | Quantities have dimension vectors d₁: M=0, L=3, T=−1, Θ=0; d₂: M=0, L=3, T=−1, Θ=0. Separately, factors have dimension vectors u₁: M=0, L=2, T=0, Θ=0; u₂: M=0, L=1, T=0, Θ=0 (their product's own dimension vector is not asked here). They are added as d₁+d₂. Decide whether the sum is dimensionally consistent. Answer consistent or inconsistent. | `consistent` | §4 |
| 79.10 | Scale Power Law Asked | Python | Q scales as Q∝x^−4. Under x→3/10·x, find the ratio Q(kx)/Q(x). | `10,000/81` | Python: `Fraction(k) ** e` |
| 79.11 | Nondimensionalization Asked | Python | q₁ has M=0, L=0, T=0, Θ=−1; q₂ has M=0, L=1, T=0, Θ=0. Decide whether the sum Q=q₁+q₂ is dimensionless. Answer dimensionless or not_dimensionless. | `not_dimensionless` | Python: per-dimension test of the sum or the product |
| 79.12 | Conservation Balance Asked | Python | A tank obeys dS/dt=r_in−c·S with r_in=3/2, c=1/2, S=1. Find dS/dt. | `1` | Python: `r_in - c * S` |
| 79.13 | Equilibrium State Asked | Python | At equilibrium, k·x=mg with k=5 and mg=15. Find x. | `3` | Python: `mg / k` |
| 79.14 | Parameter Sensitivity Asked | Python | Q depends on parameters with exponents e=[2,−3]. Under fractional shifts d=[−1/100,−1/25], find the first-order relative change σ=Σe_i·d_i. | `1/10` | Python: `sum(ei * di …)` or `sympy.Matrix(e).dot(d)` |
| 79.15 | Model Selection Prediction Asked | Python | A model has I·r²=C for data (r,I)=[(5,12/5),(1,60),(3,20/3)]. Predict I at r=2. | `15` | Python: C = I·r² from the data, then C / r² |
| 79.16 | Modeling Assembly Asked | none | dS/dt=4-1/2*2; [q]=(0,1,−2,0)*[q]^-1; e=[2,2], d=[3/100,1/50]; Q~x^2, x→2·x. Find net=dS/dt and scale=Q(kx)/Q(x). | `net=3, scale=4` | §4 |

```coverage
stages: 76.1 76.2 76.3 76.4 76.5 76.6 76.7 76.8 76.9 76.10 76.11 76.12 76.13 76.14 76.15 76.16 77.1 77.2 77.3 77.4 77.5 77.6 77.7 77.8 77.9 77.10 77.11 77.12 77.13 77.14 77.15 78.1 78.2 78.3 78.4 78.5 78.6 78.7 78.8 78.9 78.10 78.11 78.12 78.13 78.14 78.15 78.16 78.17 78.18 78.19 79.1 79.2 79.3 79.4 79.5 79.6 79.7 79.8 79.9 79.10 79.11 79.12 79.13 79.14 79.15 79.16
stage | lane | tool | status | note
76.1 | verified_goal_76_1 | lean | none | old frame: no request on 0/400 draws and an answer label the question does not ask for (§4, §8 B-1); its sibling 76.9 asks the same family by name
76.2 | verified_goal_76_2 | lean | none | old frame: no request on 0/400 draws and an answer label the question does not ask for (§4, §8 B-1); its sibling 76.10 asks the same family by name
76.3 | verified_goal_76_3 | lean | none | old frame: no request on 0/400 draws and an answer label the question does not ask for (§4, §8 B-1); its sibling 76.11 asks the same family by name
76.4 | verified_goal_76_4 | lean | none | old frame: no request on 0/400 draws and an answer label the question does not ask for (§4, §8 B-1); its sibling 76.12 asks the same family by name
76.5 | verified_goal_76_5 | lean | none | old frame: no request on 0/400 draws and an answer label the question does not ask for (§4, §8 B-1); its sibling 76.13 asks the same family by name
76.6 | verified_goal_76_6 | lean | none | old frame: no request on 0/400 draws and an answer label the question does not ask for (§4, §8 B-1); its sibling 76.14 asks the same family by name
76.7 | verified_goal_76_7 | lean | none | old frame: no request on 0/400 draws and an answer label the question does not ask for (§4, §8 B-1); its sibling 76.15 asks the same family by name
76.8 | verified_goal_76_8 | lean | none | old frame: no request on 0/400 draws and an answer label the question does not ask for (§4, §8 B-1); its sibling 76.16 asks the same family by name
76.9 | verified_goal_sibling_76_9 | lean | record | 400 rows, 70 answers, 343 instances, modal `4` 6%; leak 97/400: small answers equal to a stated number (`3` with coefficient 3), no rule
76.10 | verified_goal_sibling_76_10 | lean | none | the answer is c₀ + C, two stated numbers, 400/400 (§4, §8 B-4)
76.11 | verified_goal_sibling_76_11 | lean | record | 400 rows, 44 answers, 322 instances, modal `0` 10%; leak 115/400: b = 0 gives x* = 0 (41), x₀ = x* (17), a = 2 gives x* = −b (30), other coincidences (27); each is the formula's value
76.12 | verified_goal_sibling_76_12 | lean | none | eigenvalue encoding with two readings that disagree on 63/400 draws (§4, §8 B-5)
76.13 | verified_goal_sibling_76_13 | lean | record | 131 rows, 4 answers, 79 instances, modal `unstable, inconclusive` 34%; kept 131/400: the one-equilibrium template (186) always answers `inconclusive` (§8 B-6) and 83 two-equilibrium draws lose a sign to the reader (§8 B-13), both excluded
76.14 | verified_goal_sibling_76_14 | lean | record | 400 rows, 260 answers, 388 instances, modal `[0, 0]` 2%; leak 83/400: diagonal or swap matrices with x_t equal to x₀ up to sign
76.15 | verified_goal_sibling_76_15 | lean | record | 400 rows, 376 answers, 400 instances, modal `1` 1%
76.16 | verified_goal_sibling_76_16 | lean | record | 287 rows, 54 answers, 282 instances, modal `0, stable, unstable` 13%; kept 287/400: 113 draws lose a sign to the reader (§8 B-13), excluded; leak 124/287 is the fixed point, as in 76.11
77.1 | verified_goal_77_1 | python | none | TERM question `round_half_up(v, dp)` with no sibling; no kept Python API rounds (R-9) and a Lean statement is the arithmetic shadow (§4, §8 B-2)
77.2 | verified_goal_77_2 | python | none | old frame: no request on 0/400 draws and an answer label the question does not ask for (§4, §8 B-1); its sibling 77.9 asks the same family by name
77.3 | verified_goal_77_3 | python | none | old frame: no request on 0/400 draws and an answer label the question does not ask for (§4, §8 B-1); its sibling 77.10 asks the same family by name
77.4 | verified_goal_77_4 | lean | none | old frame: no request on 0/400 draws and an answer label the question does not ask for (§4, §8 B-1); its sibling 77.11 asks the same family by name
77.5 | verified_goal_77_5 | python | none | old frame: no request on 0/400 draws and an answer label the question does not ask for (§4, §8 B-1); its sibling 77.12 asks the same family by name
77.6 | verified_goal_77_6 | python | none | old frame: no request on 0/400 draws and an answer label the question does not ask for (§4, §8 B-1); its sibling 77.13 asks the same family by name
77.7 | verified_goal_77_7 | lean | none | old frame: no request on 0/400 draws and an answer label the question does not ask for (§4, §8 B-1); its sibling 77.14 asks the same family by name
77.8 | verified_goal_77_8 | python | none | old frame: no request on 0/400 draws and an answer label the question does not ask for (§4, §8 B-1); its sibling 77.15 asks the same family by name
77.9 | verified_goal_sibling_77_9 | python | record | 277 rows, 80 answers, 234 instances, modal `defined, rho=1/300` 6%; kept 277/400: `Given f(x)=0` (123) decides `rel_undefined` by a literal (N-35), excluded; the response is ρ (§7)
77.10 | verified_goal_sibling_77_10 | python | none | the halving count decides the verdict, 128/128 and 272/272 (§4, §8 B-7)
77.11 | verified_goal_sibling_77_11 | lean | record | 400 rows, 217 answers, 270 instances, modal `zero_derivative` 26%; `zero_derivative` 104/400; f is written in place in both outcomes, so the verdict weight is `=` (label) or `≠` (value branch) and the value weight is x₁, not the DSL word `regular` (§2, §7)
77.12 | verified_goal_sibling_77_12 | python | record | 400 rows, 82 answers, 368 instances, modal `−2` 9%; leak 79/400: small integrals equal to a stated number
77.13 | verified_goal_sibling_77_13 | python | none | forward, backward or centred quotient drawn and not stated; 195/308 draws disagree across rules (§4, §8 B-8)
77.14 | verified_goal_sibling_77_14 | lean | record | 400 rows, 150 answers, 331 instances, modal `undefined` 28%; `undefined` 112/400; f is written in place in both outcomes, so the verdict weight is `=` (label) or `≠` (value branch); leak 41/400 small κ equal to a stated number
77.15 | verified_goal_sibling_77_15 | python | none | bracket, halving and tolerance never reach x₁ (D-37), 400/400 (§4, §8 B-10)
78.1 | verified_goal_78_1 | lean | none | old frame: no request on 0/400 draws and an answer label the question does not ask for (§4, §8 B-1); its sibling 78.10 and 78.11 asks the same family by name
78.2 | verified_goal_78_2 | python | none | old frame: no request on 0/400 draws and an answer label the question does not ask for (§4, §8 B-1); its sibling 78.12 asks the same family by name
78.3 | verified_goal_78_3 | python | none | old frame: no request on 0/400 draws and an answer label the question does not ask for (§4, §8 B-1); its sibling 78.13 asks the same family by name
78.4 | verified_goal_78_4 | python | none | old frame: no request on 0/400 draws and an answer label the question does not ask for (§4, §8 B-1); its sibling 78.14 asks the same family by name
78.5 | verified_goal_78_5 | python | none | old frame: no request on 0/400 draws and an answer label the question does not ask for (§4, §8 B-1); its sibling 78.15 asks the same family by name
78.6 | verified_goal_78_6 | python | none | old frame: no request on 0/400 draws and an answer label the question does not ask for (§4, §8 B-1); its sibling 78.16 asks the same family by name
78.7 | verified_goal_78_7 | python | none | old frame: no request on 0/400 draws and an answer label the question does not ask for (§4, §8 B-1); its sibling 78.17 asks the same family by name
78.8 | verified_goal_78_8 | python | none | old frame: no request on 0/400 draws and an answer label the question does not ask for (§4, §8 B-1); its sibling 78.18 asks the same family by name
78.9 | verified_goal_78_9 | python | none | old frame: no request on 0/400 draws and an answer label the question does not ask for (§4, §8 B-1); its sibling 78.19 asks the same family by name
78.10 | verified_goal_sibling_78_10 | lean | record | 400 rows, 71 answers, 188 instances, modal `7/4` 28%; two op lines: cross-entropy (new op) and entropy (band 37's `entropy_bits`)
78.11 | verified_goal_sibling_78_11 | python | record | 400 rows, 2 answers, 340 instances, modal `finite` 51%; 2 answers over 11 shapes of p and q; `infinite` exactly when q writes an entry as an integer, 400/400: that is the support test itself (a 0 where p > 0)
78.12 | verified_goal_sibling_78_12 | python | none | the template fixes the answer: 209/209 give 1, 191/191 give 3/2; 20 instances (§4, §8 B-11)
78.13 | verified_goal_sibling_78_13 | python | record | 400 rows, 4 answers, 141 instances, modal `0` 36%; leak 379/400 is the index: the question lists the indices `0..3` (the 26.1 false positive)
78.14 | verified_goal_sibling_78_14 | python | record | 400 rows, 140 answers, 367 instances, modal `3` 4%
78.15 | verified_goal_sibling_78_15 | python | record | 400 rows, 4 answers, 400 instances, modal `1` 38%; 145/400 draws mix an integer and a fraction in one tuple column (§8 B-14) and compile since 3f2124b; leak 312/400 is the index (`Models 0..1`)
78.16 | verified_goal_sibling_78_16 | python | record | 400 rows, 61 answers, 397 instances, modal `7` 6%; leak 53/400: small z equal to a stated number
78.17 | verified_goal_sibling_78_17 | python | record | 400 rows, 135 answers, 328 instances, modal `281/800` 2%
78.18 | verified_goal_sibling_78_18 | python | none | the class fixes the answer: 205/205 give 1, 195/195 give 2 (§4, §8 B-11)
78.19 | verified_goal_sibling_78_19 | python | none | p = (1/2,1/2) on 400/400: the H field is the constant 1 (§4, §8 B-11)
79.1 | verified_goal_79_1 | python | none | old frame: no request on 0/400 draws and an answer label the question does not ask for (§4, §8 B-1); its sibling 79.9 asks the same family by name
79.2 | verified_goal_79_2 | python | none | old frame: no request on 0/400 draws and an answer label the question does not ask for (§4, §8 B-1); its sibling 79.10 asks the same family by name
79.3 | verified_goal_79_3 | python | none | old frame: no request on 0/400 draws and an answer label the question does not ask for (§4, §8 B-1); its sibling 79.11 asks the same family by name
79.4 | verified_goal_79_4 | python | none | old frame: no request on 0/400 draws and an answer label the question does not ask for (§4, §8 B-1); its sibling 79.12 asks the same family by name
79.5 | verified_goal_79_5 | python | none | old frame: no request on 0/400 draws and an answer label the question does not ask for (§4, §8 B-1); its sibling 79.13 asks the same family by name
79.6 | verified_goal_79_6 | python | none | old frame: no request on 0/400 draws and an answer label the question does not ask for (§4, §8 B-1); its sibling 79.14 asks the same family by name
79.7 | verified_goal_79_7 | python | none | old frame around 79.15's instance (393/400 seeds give the same answer and numbers); the frame's other words name no quantity (§4, §8 B-1)
79.8 | verified_goal_79_8 | python | none | old frame: no request on 0/400 draws and an answer label the question does not ask for (§4, §8 B-1); its sibling 79.16 asks the same family by name
79.9 | verified_goal_sibling_79_9 | python | none | u₁ and u₂ are never read (D-37), 400/400 (§4, §8 B-10)
79.10 | verified_goal_sibling_79_10 | python | record | 400 rows, 259 answers, 328 instances, modal `125/343` 1%
79.11 | verified_goal_sibling_79_11 | python | record | 400 rows, 2 answers, 215 instances, modal `dimensionless` 51%; 2 answers; the sum is dimensionless only when both vectors are 0, the product when the exponents cancel (400/400)
79.12 | verified_goal_sibling_79_12 | python | record | 381 rows, 102 answers, 331 instances, modal `1` 5%; kept 381/400: `S=0` (19) copies r_in (§8 B-12), degenerate
79.13 | verified_goal_sibling_79_13 | python | record | 352 rows, 131 answers, 202 instances, modal `20` 5%; kept 352/400: `k=1` (48) copies mg (§8 B-12), degenerate
79.14 | verified_goal_sibling_79_14 | python | record | 400 rows, 52 answers, 393 instances, modal `−3/50` 6%
79.15 | verified_goal_sibling_79_15 | python | record | 400 rows, 58 answers, 393 instances, modal `5/2` 5%, leak 0/400; 319/400 draws mix an integer and a fraction in the I column (§8 B-14) and compile since 3f2124b
79.16 | verified_goal_sibling_79_16 | python | none | `[q]`, e and d are never asked (D-37), 400/400 (§4, §8 B-10)
```

Counts: 66 rows; 23 `record` (9 Lean, 14 Python), 0 `beside`, 43 `none` (33 old stages, 10 siblings). A none row's tool is the tool its lane would take. The counts in the notes are over the AFTER admission of seeds 1-400 (§5).

## 2. Tool

Bands 31-84: Lean when the lane passes the probe of STYLE §6.1 (the statement states the property the question
asks about, not an arithmetic shadow of it), else Python.

Lean (9 lanes). The statement is the object of the question:

- 76.9: `deriv (fun x => C * Real.exp (p x)) x₀ = ?1` with p a binder and `p x₀ = 0` a hypothesis; the proof is the
  `HasDerivAt` chain of p, then `.exp.const_mul`.
- 76.11: the closed form `∀ n, x n - ?1 = a ^ n * (x₀ - ?1)` of the stated recurrence (induction,
  `linear_combination`); the uniqueness theorem shows that the hole is the fixed point.
- 76.13: the class of each equilibrium is the sign of `deriv g e` (`0 < deriv g e`, `deriv g e < 0`,
  `deriv g e = 0`), the rule the question states.
- 76.14: the t-th term of `x (k + 1) = M.mulVec (x k)`, through `x k = (M ^ k).mulVec x₀` (induction, `pow_succ'`,
  `Matrix.mulVec_mulVec`) and `decide +kernel`.
- 76.15: the curve the question writes, `(fun t => K / (1 + ?1 * Real.exp (-(r * t)))) 0 = P₀`.
- 76.16: the 76.13 signs and the 76.11 closed form in one statement; the signs come first, so the pattern's first
  difference is a class.
- 77.11: `deriv f x₀ ≠ 0 ∧ x₀ - f x₀ / deriv f x₀ = ?1`, or `deriv f x₀ = 0` (label `zero_derivative`).
- 77.14: `f x ≠ 0 ∧ |x * deriv f x / f x| = ?1`, or `f x = 0` (label `undefined`).
- In 77.11 and 77.14, f is written in place (`(fun x : ℝ => x ^ 2 - 6)`) in both outcomes, with no binder. The two
  statements then have one binder shape and part at `=` / `≠` after the shared `deriv f x₀` / `f x`, where the verdict
  weight lands. A binder in the value outcome only made them part at the signature (`(` against `:`), a structural
  token (audit q-lean W4; W-VB72 72.18). The proof names the chain on the in-place function
  (`have h1 : ∀ x : ℝ, HasDerivAt (fun x : ℝ => …) (…) x`).
- 78.10: `-∑ i, p i * Real.logb 2 (q i) = ?1` for a dyadic q (`Real.logb_inv`, `Real.logb_pow`), or the band-37
  entropy statement.

Python (14 lanes). Each answer is a definition evaluated at the stated numbers: a first-order relative error bound
(77.9), a composite quadrature rule (77.12), a support test (78.11), an argmax or argmin over a list (78.13, 78.15),
an MSE (78.14), a dot product (78.16), a Brier score (78.17), a power-law ratio (79.10), a per-dimension test of a sum
or product (79.11), a balance (79.12, 79.13), a first-order sensitivity (79.14), an inverse-square fit (79.15). A Lean
statement of these is the arithmetic itself (`(4 : ℚ) + 7 * (1 / 4) < 7 + 6 * (1 / 4)`): the shadow §6.1 excludes. Each op
has two emitters with different honest shapes (a `Fraction` and a `sympy.Rational` program, a direct sum and a
decomposition, `any` and `all`, a dict keyed by index with `max(L, key=L.get)` and `max` over pairs), except 79.12's
all-integer shape `r_in − c·S`, which has one.

## 3. Tool records

**76.9.** Largest admitted record of seeds 1-400: seed 140, 361 trained tokens. Records: seed 140.

```lane
stage: 76.9
lane: verified_goal_sibling_76_9
tool: lean
kind: value
type: rational
hole-type: ℝ
op: search('powers[)] -?[0-9]+,-?[0-9]+,-?[0-9]+,-?[0-9]+,', q) => b76_exp_poly_derivative(e2, e3, n1, n2, n3, n4, n5, n6)
op: b76_exp_poly_derivative(e2, e3, n1, n2, n3, n4, n5)
```

```record
stage: 76.9
lane: verified_goal_sibling_76_9
seed: 140
source: sampler
tool: lean
kind: value
tokens: 337
---
y=C·e^p(x) solves y'=p'(x)y. p has coefficients (ascending powers) 0,4,6,2, with p(-2)=0. Given C=-5/3, x0=-2. Find y'(x0).
<|tool|>lean
import Mathlib
theorem t (p : ℝ → ℝ) (h1 : p = fun x : ℝ => 0 + 4 * x + 6 * x ^ 2 + 2 * x ^ 3) (h2 : p (-2) = 0) : deriv (fun x : ℝ => -5 / 3 * Real.exp (p x)) (-2) = -20 / 3 := by
  have h3 : ∀ x : ℝ, HasDerivAt p (4 + 12 * x + 6 * x ^ 2) x := fun x : ℝ =>
    h1 ▸ ((((hasDerivAt_const x (0 : ℝ)).add ((hasDerivAt_id x).const_mul 4)).add ((hasDerivAt_pow 2 x).const_mul 6)).add ((hasDerivAt_pow 3 x).const_mul 2)).congr_deriv (by ring)
  rw [((h3 (-2)).exp.const_mul (-5 / 3)).deriv, h2]
  norm_num
<|/tool|>
<|A|>−20/3<|/A|><|endoftext|>
```

**76.11.** Largest admitted record of seeds 1-400: seed 14, 252 trained tokens. Records: seed 14.

```lane
stage: 76.11
lane: verified_goal_sibling_76_11
tool: lean
kind: value
type: rational
hole-type: ℝ
op: search('=[(]-?[0-9]+/[0-9]+[)]x_n', q) => b76_affine_fixed_point(n1, n2, n3, n4, n5, n6, n7, n8, n9)
op: b76_affine_fixed_point(n1, n2, n3, n4, n5, n6, n7)
```

```record
stage: 76.11
lane: verified_goal_sibling_76_11
seed: 14
source: sampler
tool: lean
kind: value
tokens: 227
---
A recurrence is x_(n+1)=(-1/2)x_n+(5), with x_0=4. It has a fixed point x* satisfying x*=(-1/2)x*+(5) (independent of x0). Find x*.
<|tool|>lean
import Mathlib
theorem t (x : ℕ → ℝ) (h1 : x 0 = 4) (h2 : ∀ n : ℕ, x (n + 1) = -1 / 2 * x n + 5) : ∀ n : ℕ, x n - (10 / 3) = (-1 / 2) ^ n * (4 - (10 / 3)) := by
  intro n
  induction n with
  | zero => rw [h1]; norm_num
  | succ k h3 => rw [h2 k, pow_succ]; linear_combination (-1 / 2) * h3
<|/tool|>
<|A|>10/3<|/A|><|endoftext|>
```

**76.13.** Largest admitted record of seeds 1-400: seed 279, 370 trained tokens. Records: seeds 279, 1, 14, 12.

```lane
stage: 76.13
lane: verified_goal_sibling_76_13
tool: lean
kind: verdict
type: stable, inconclusive => label
type: inconclusive, stable => label
type: inconclusive, unstable => label
type: unstable, inconclusive => label
wording: 1
exclude: search('equilibria -?[0-9]+ [(]', q)
exclude: search('powers[)] -', q)
op: b76_flow_classes(n1, n2, n3, n4, n5, n6, n7, n8, n9)
```

```record
stage: 76.13
lane: verified_goal_sibling_76_13
seed: 279
source: sampler
tool: lean
kind: verdict
tokens: 346
---
A 1-D flow x'=g(x) has g with coefficients (ascending powers) 18,30,14,2 and equilibria -3,-1 (g(equilibrium)=0; a repeated equilibrium is listed once). Classify each, in the order given, as stable, unstable or inconclusive by the sign of g' there (inconclusive when g'=0, which also means the equilibrium is repeated).
<|tool|>lean
import Mathlib
theorem t (g : ℝ → ℝ) (h1 : g = fun x : ℝ => 18 + 30 * x + 14 * x ^ 2 + 2 * x ^ 3) : deriv g (-3) = 0 ∧ 0 < deriv g (-1) := by
  have h2 : ∀ x : ℝ, HasDerivAt g (30 + 28 * x + 6 * x ^ 2) x := fun x : ℝ =>
    h1 ▸ ((((hasDerivAt_const x (18 : ℝ)).add ((hasDerivAt_id x).const_mul 30)).add ((hasDerivAt_pow 2 x).const_mul 14)).add ((hasDerivAt_pow 3 x).const_mul 2)).congr_deriv (by ring)
  rw [(h2 (-3)).deriv, (h2 (-1)).deriv]
  norm_num
<|/tool|>
<|A|>inconclusive, unstable<|/A|><|endoftext|>
```
```record
stage: 76.13
lane: verified_goal_sibling_76_13
seed: 1
source: sampler
tool: lean
kind: verdict
tokens: 335
---
A 1-D flow x'=g(x) has g with coefficients (ascending powers) 9,-3,-5,-1 and equilibria -3,1 (g(equilibrium)=0; a repeated equilibrium is listed once). Classify each, in the order given, as stable, unstable or inconclusive by the sign of g' there (inconclusive when g'=0, which also means the equilibrium is repeated).
<|tool|>lean
import Mathlib
theorem t (g : ℝ → ℝ) (h1 : g = fun x : ℝ => 9 - 3 * x - 5 * x ^ 2 - 1 * x ^ 3) : deriv g (-3) = 0 ∧ deriv g 1 < 0 := by
  have h2 : ∀ x : ℝ, HasDerivAt g (-3 - 10 * x - 3 * x ^ 2) x := fun x : ℝ =>
    h1 ▸ ((((hasDerivAt_const x (9 : ℝ)).sub ((hasDerivAt_id x).const_mul 3)).sub ((hasDerivAt_pow 2 x).const_mul 5)).sub ((hasDerivAt_pow 3 x).const_mul 1)).congr_deriv (by ring)
  rw [(h2 (-3)).deriv, (h2 1).deriv]
  norm_num
<|/tool|>
<|A|>inconclusive, stable<|/A|><|endoftext|>
```
```record
stage: 76.13
lane: verified_goal_sibling_76_13
seed: 14
source: sampler
tool: lean
kind: verdict
tokens: 342
---
A 1-D flow x'=g(x) has g with coefficients (ascending powers) 18,-30,14,-2 and equilibria 1,3 (g(equilibrium)=0; a repeated equilibrium is listed once). Classify each, in the order given, as stable, unstable or inconclusive by the sign of g' there (inconclusive when g'=0, which also means the equilibrium is repeated).
<|tool|>lean
import Mathlib
theorem t (g : ℝ → ℝ) (h1 : g = fun x : ℝ => 18 - 30 * x + 14 * x ^ 2 - 2 * x ^ 3) : deriv g 1 < 0 ∧ deriv g 3 = 0 := by
  have h2 : ∀ x : ℝ, HasDerivAt g (-30 + 28 * x - 6 * x ^ 2) x := fun x : ℝ =>
    h1 ▸ ((((hasDerivAt_const x (18 : ℝ)).sub ((hasDerivAt_id x).const_mul 30)).add ((hasDerivAt_pow 2 x).const_mul 14)).sub ((hasDerivAt_pow 3 x).const_mul 2)).congr_deriv (by ring)
  rw [(h2 1).deriv, (h2 3).deriv]
  norm_num
<|/tool|>
<|A|>stable, inconclusive<|/A|><|endoftext|>
```
```record
stage: 76.13
lane: verified_goal_sibling_76_13
seed: 12
source: sampler
tool: lean
kind: verdict
tokens: 340
---
A 1-D flow x'=g(x) has g with coefficients (ascending powers) 18,6,-10,2 and equilibria -1,3 (g(equilibrium)=0; a repeated equilibrium is listed once). Classify each, in the order given, as stable, unstable or inconclusive by the sign of g' there (inconclusive when g'=0, which also means the equilibrium is repeated).
<|tool|>lean
import Mathlib
theorem t (g : ℝ → ℝ) (h1 : g = fun x : ℝ => 18 + 6 * x - 10 * x ^ 2 + 2 * x ^ 3) : 0 < deriv g (-1) ∧ deriv g 3 = 0 := by
  have h2 : ∀ x : ℝ, HasDerivAt g (6 - 20 * x + 6 * x ^ 2) x := fun x : ℝ =>
    h1 ▸ ((((hasDerivAt_const x (18 : ℝ)).add ((hasDerivAt_id x).const_mul 6)).sub ((hasDerivAt_pow 2 x).const_mul 10)).add ((hasDerivAt_pow 3 x).const_mul 2)).congr_deriv (by ring)
  rw [(h2 (-1)).deriv, (h2 3).deriv]
  norm_num
<|/tool|>
<|A|>unstable, inconclusive<|/A|><|endoftext|>
```

**76.14.** Largest admitted record of seeds 1-400: seed 36, 338 trained tokens. Records: seed 36.

```lane
stage: 76.14
lane: verified_goal_sibling_76_14
tool: lean
kind: value
type: tuple
read: [$0, $1] => ($0, $1)
hole-type: ℤ ; ℤ
op: b76_matrix_recurrence(n1, n2, n3, n4, n5, n6, n7, n8, n9, n10)
```

```record
stage: 76.14
lane: verified_goal_sibling_76_14
seed: 36
source: sampler
tool: lean
kind: value
tokens: 318
---
A 2-vector evolves by x_(k+1)=M·x_k with M=0,-2;-2,0 (rows), x_0=(-3,-3). Find x_4 as a list [first, second].
<|tool|>lean
import Mathlib
theorem t (x : ℕ → Fin 2 → ℤ) (h1 : x 0 = ![-3, -3]) (h2 : ∀ k : ℕ, x (k + 1) = (!![0, -2; -2, 0] : Matrix (Fin 2) (Fin 2) ℤ).mulVec (x k)) : x 4 = ![-48, -48] := by
  have h3 : ∀ k : ℕ, x k = ((!![0, -2; -2, 0] : Matrix (Fin 2) (Fin 2) ℤ) ^ k).mulVec ![-3, -3] := fun k : ℕ => by
    induction k with
    | zero => rw [h1, pow_zero, Matrix.one_mulVec]
    | succ k h4 => rw [h2, h4, pow_succ', Matrix.mulVec_mulVec]
  exact (h3 4).trans (by decide +kernel)
<|/tool|>
<|A|>[−48, −48]<|/A|><|endoftext|>
```

**76.15.** Largest admitted record of seeds 1-400: seed 10, 141 trained tokens. Records: seed 10.

```lane
stage: 76.15
lane: verified_goal_sibling_76_15
tool: lean
kind: value
type: rational
hole-type: ℝ
op: search('r=[0-9]+/[0-9]+', q) => b76_logistic_coefficient(n1, n2, n3, n4, n5, n6)
op: b76_logistic_coefficient(n1, n2, n3, n4, n5)
```

```record
stage: 76.15
lane: verified_goal_sibling_76_15
seed: 10
source: sampler
tool: lean
kind: value
tokens: 119
---
A population follows P(t)=K/(1+C·e^(-rt)) with r=1/2, K=133, P(0)=148. Find C.
<|tool|>lean
import Mathlib
theorem t : (fun t : ℝ => 133 / (1 + (-15 / 148) * Real.exp (-(1 / 2 * t)))) 0 = 148 := by
  norm_num
<|/tool|>
<|A|>−15/148<|/A|><|endoftext|>
```

**76.16.** Largest admitted record of seeds 1-400: seed 325, 528 trained tokens. Records: seeds 325, 5.

```lane
stage: 76.16
lane: verified_goal_sibling_76_16
tool: lean
kind: value verdict
type: rational
hole-type: ℝ
type: $0, stable, unstable => pattern
type: $0, unstable, stable => pattern
exclude: search('powers[)] -', q)
op: search('=[(]-?[0-9]+/[0-9]+[)]x_n', q) => b76_fixed_point_and_flow(n1, n2, n3, n4, n5, n6, n7, n8, n9, n10, n11, n12, n13, n14, n15)
op: b76_fixed_point_and_flow(n1, n2, n3, n4, n5, n6, n7, n8, n9, n10, n11, n12, n13)
```

```record
stage: 76.16
lane: verified_goal_sibling_76_16
seed: 325
source: sampler
tool: lean
kind: value
tokens: 507
---
A flow x'=g(x) has g with coefficients (ascending powers) 2,1,-1 and equilibria -1,2 (g(equilibrium)=0). A separate map is x_(n+1)=(-1/2)x_n+(-1), with x_0=2 and fixed point x* satisfying x*=(-1/2)x*+(-1) (independent of x0). Find the map's fixed point x*, and classify each of the flow's equilibria, in the order given, as stable, unstable or inconclusive by the sign of g' there.
<|tool|>lean
import Mathlib
theorem t (g : ℝ → ℝ) (h1 : g = fun x : ℝ => 2 + 1 * x - 1 * x ^ 2) (x : ℕ → ℝ) (h2 : x 0 = 2) (h3 : ∀ n : ℕ, x (n + 1) = -1 / 2 * x n - 1) : 0 < deriv g (-1) ∧ deriv g 2 < 0 ∧ ∀ n : ℕ, x n - (-2 / 3) = (-1 / 2) ^ n * (2 - (-2 / 3)) := by
  have h4 : ∀ x : ℝ, HasDerivAt g (1 - 2 * x) x := fun x : ℝ =>
    h1 ▸ (((hasDerivAt_const x (2 : ℝ)).add ((hasDerivAt_id x).const_mul 1)).sub ((hasDerivAt_pow 2 x).const_mul 1)).congr_deriv (by ring)
  rw [(h4 (-1)).deriv, (h4 2).deriv]
  refine ⟨by norm_num, by norm_num, fun n : ℕ => ?_⟩
  induction n with
  | zero => rw [h2]; norm_num
  | succ k h5 => rw [h3 k, pow_succ]; linear_combination (-1 / 2) * h5
<|/tool|>
<|A|>−2/3, unstable, stable<|/A|><|endoftext|>
```
```record
stage: 76.16
lane: verified_goal_sibling_76_16
seed: 5
source: sampler
tool: lean
kind: value
tokens: 492
---
A flow x'=g(x) has g with coefficients (ascending powers) 0,-4,2 and equilibria 0,2 (g(equilibrium)=0). A separate map is x_(n+1)=(1/2)x_n+(4), with x_0=0 and fixed point x* satisfying x*=(1/2)x*+(4) (independent of x0). Find the map's fixed point x*, and classify each of the flow's equilibria, in the order given, as stable, unstable or inconclusive by the sign of g' there.
<|tool|>lean
import Mathlib
theorem t (g : ℝ → ℝ) (h1 : g = fun x : ℝ => 0 - 4 * x + 2 * x ^ 2) (x : ℕ → ℝ) (h2 : x 0 = 0) (h3 : ∀ n : ℕ, x (n + 1) = 1 / 2 * x n + 4) : deriv g 0 < 0 ∧ 0 < deriv g 2 ∧ ∀ n : ℕ, x n - 8 = (1 / 2) ^ n * (0 - 8) := by
  have h4 : ∀ x : ℝ, HasDerivAt g (-4 + 4 * x) x := fun x : ℝ =>
    h1 ▸ (((hasDerivAt_const x (0 : ℝ)).sub ((hasDerivAt_id x).const_mul 4)).add ((hasDerivAt_pow 2 x).const_mul 2)).congr_deriv (by ring)
  rw [(h4 0).deriv, (h4 2).deriv]
  refine ⟨by norm_num, by norm_num, fun n : ℕ => ?_⟩
  induction n with
  | zero => rw [h2]; norm_num
  | succ k h5 => rw [h3 k, pow_succ]; linear_combination (1 / 2) * h5
<|/tool|>
<|A|>8, stable, unstable<|/A|><|endoftext|>
```

**77.9.** Largest admitted record of seeds 1-400: seed 390, 197 trained tokens. Records: seed 390.

```lane
stage: 77.9
lane: verified_goal_sibling_77_9
tool: python
type: rational
read: defined, rho=$0 => $0
exclude: search('Given f[(]x[)]=0,', q)
op: search("f'[(]x[)]=−?[0-9]+/", q) and search('Given f[(]x[)]=−?[0-9]+/', q) => b77_relative_error_fff(n1, n2, n3, n4, n5, n6)
op: search("f'[(]x[)]=−?[0-9]+/", q) => b77_relative_error_ffi(n1, n2, n3, n4, n5)
op: search('Given f[(]x[)]=−?[0-9]+/', q) => b77_relative_error_iff(n1, n2, n3, n4, n5)
op: b77_relative_error_ifi(n1, n2, n3, n4)
```

```record
stage: 77.9
lane: verified_goal_sibling_77_9
seed: 390
source: sampler
tool: python
kind: value
tokens: 173
---
Let f satisfy f'(x)=−5/2 and |Δx|≤1/1,000 near x, with |Δy|≤|f'(x)|·|Δx| by the first-order bound. Given f(x)=9/2, decide whether the relative error ρ=|Δy|/|f(x)| is defined. If defined, give ρ; if not, give rel_undefined.
<|tool|>python
import sympy
print(sympy.Abs(sympy.Rational(-5, 2)) * sympy.Rational(1, 1000) / sympy.Abs(sympy.Rational(9, 2)))
<|/tool|>
<|A|>defined, rho=1/1,800<|/A|><|endoftext|>
```

**77.11.** Largest admitted record of seeds 1-400: seed 6, 290 trained tokens. Records: seeds 6, 10.

```lane
stage: 77.11
lane: verified_goal_sibling_77_11
tool: lean
kind: value verdict
type: rational
read: regular, x1=$0 => $0
hole-type: ℝ
type: zero_derivative => label
op: search('x₀=−?[0-9]+/', q) => b77_newton_step_or_zero(e1, n1, n2, n3, n4)
op: b77_newton_step_or_zero(e1, n1, n2, n3)
```

```record
stage: 77.11
lane: verified_goal_sibling_77_11
seed: 6
source: sampler
tool: lean
kind: value
tokens: 273
---
Let f(x)=x²−27, x₀=−5/4. Decide whether f′(x₀)=0. If so, give zero_derivative; if not, give the one Newton step x₁.
<|tool|>lean
import Mathlib
theorem t : deriv (fun x : ℝ => x ^ 2 - 27) (-5 / 4) ≠ 0 ∧ -5 / 4 - (fun x : ℝ => x ^ 2 - 27) (-5 / 4) / deriv (fun x : ℝ => x ^ 2 - 27) (-5 / 4) = -457 / 40 := by
  have h1 : ∀ x : ℝ, HasDerivAt (fun x : ℝ => x ^ 2 - 27) (2 * x) x := fun x : ℝ =>
    ((hasDerivAt_pow 2 x).sub_const 27).congr_deriv (by ring)
  rw [(h1 (-5 / 4)).deriv]
  norm_num
<|/tool|>
<|A|>regular, x1=−457/40<|/A|><|endoftext|>
```
```record
stage: 77.11
lane: verified_goal_sibling_77_11
seed: 10
source: sampler
tool: lean
kind: verdict
tokens: 132
---
Let f(x)=x²−20, x₀=0. Decide whether f′(x₀)=0. If so, give zero_derivative; if not, give the one Newton step x₁.
<|tool|>lean
import Mathlib
theorem t : deriv (fun x : ℝ => x ^ 2 - 20) 0 = 0 := by
  exact ((hasDerivAt_pow 2 (0 : ℝ)).sub_const 20).deriv.trans (by norm_num)
<|/tool|>
<|A|>zero_derivative<|/A|><|endoftext|>
```

**77.12.** Largest admitted record of seeds 1-400: seed 268, 183 trained tokens. Records: seed 268.

```lane
stage: 77.12
lane: verified_goal_sibling_77_12
tool: python
type: rational
op: search('midpoint', q) and len(n) == 7 => b77_midpoint_rule(e1, n5, n6, n7)
op: search('midpoint', q) and len(n) == 6 => b77_midpoint_rule(e1, n4, n5, n6)
op: search('midpoint', q) and len(n) == 5 => b77_midpoint_rule(e1, n3, n4, n5)
op: search('midpoint', q) and len(n) == 4 => b77_midpoint_rule(e1, n2, n3, n4)
op: search('midpoint', q) and len(n) == 3 => b77_midpoint_rule(e1, n1, n2, n3)
op: search('trapezoid', q) and len(n) == 7 => b77_trapezoid_rule(e1, n5, n6, n7)
op: search('trapezoid', q) and len(n) == 6 => b77_trapezoid_rule(e1, n4, n5, n6)
op: search('trapezoid', q) and len(n) == 5 => b77_trapezoid_rule(e1, n3, n4, n5)
op: search('trapezoid', q) and len(n) == 4 => b77_trapezoid_rule(e1, n2, n3, n4)
op: search('trapezoid', q) and len(n) == 3 => b77_trapezoid_rule(e1, n1, n2, n3)
```

```record
stage: 77.12
lane: verified_goal_sibling_77_12
seed: 268
source: sampler
tool: python
kind: value
tokens: 154
---
Let f(x)=-3+3x+2x^2 on [−2,−1]. Use the trapezoid rule with n=2 subintervals to find ∫f dx.
<|tool|>python
import sympy
x = sympy.symbols('x')
h = sympy.Rational(-1 + 2, 2)
print(h * sum((-3 + 3 * x + 2 * x ** 2).subs(x, -2 + i * h) * (1 if 0 < i < 2 else sympy.Rational(1, 2)) for i in range(2 + 1)))
<|/tool|>
<|A|>−11/4<|/A|><|endoftext|>
```

**77.14.** Largest admitted record of seeds 1-400: seed 235, 433 trained tokens. Records: seeds 235, 1.

```lane
stage: 77.14
lane: verified_goal_sibling_77_14
tool: lean
kind: value verdict
type: rational
read: defined, kappa=$0 => $0
hole-type: ℝ
type: undefined => label
op: b77_condition_number_or_undefined(n1, n2, n3, n4, n5)
```

```record
stage: 77.14
lane: verified_goal_sibling_77_14
seed: 235
source: sampler
tool: lean
kind: value
tokens: 416
---
Let f have coefficients (ascending degree) c₀=−5, c₁=−2, c₂=−4, c₃=−3, x=−4. Decide whether the condition number κ=|x·f′(x)/f(x)| is defined. If not, give undefined; if so, give κ.
<|tool|>lean
import Mathlib
theorem t : (fun x : ℝ => -5 - 2 * x - 4 * x ^ 2 - 3 * x ^ 3) (-4) ≠ 0 ∧ |-4 * deriv (fun x : ℝ => -5 - 2 * x - 4 * x ^ 2 - 3 * x ^ 3) (-4) / (fun x : ℝ => -5 - 2 * x - 4 * x ^ 2 - 3 * x ^ 3) (-4)| = 456 / 131 := by
  have h1 : ∀ x : ℝ, HasDerivAt (fun x : ℝ => -5 - 2 * x - 4 * x ^ 2 - 3 * x ^ 3) (-2 - 8 * x - 9 * x ^ 2) x := fun x : ℝ =>
    ((((hasDerivAt_const x (-5 : ℝ)).sub ((hasDerivAt_id x).const_mul 2)).sub ((hasDerivAt_pow 2 x).const_mul 4)).sub ((hasDerivAt_pow 3 x).const_mul 3)).congr_deriv (by ring)
  rw [(h1 (-4)).deriv]
  norm_num [abs_of_pos, abs_of_neg]
<|/tool|>
<|A|>defined, kappa=456/131<|/A|><|endoftext|>
```
```record
stage: 77.14
lane: verified_goal_sibling_77_14
seed: 1
source: sampler
tool: lean
kind: verdict
tokens: 138
---
Let f have coefficients (ascending degree) c₀=12, c₁=7, c₂=1, c₃=0, x=−3. Decide whether the condition number κ=|x·f′(x)/f(x)| is defined. If not, give undefined; if so, give κ.
<|tool|>lean
import Mathlib
theorem t : (fun x : ℝ => 12 + 7 * x + 1 * x ^ 2 + 0 * x ^ 3) (-3) = 0 := by
  norm_num
<|/tool|>
<|A|>undefined<|/A|><|endoftext|>
```

**78.10.** Largest admitted record of seeds 1-400: seed 10, 483 trained tokens. Records: seed 10.

```lane
stage: 78.10
lane: verified_goal_sibling_78_10
tool: lean
kind: value
type: rational
hole-type: ℝ
op: search('cross-entropy', q) => b78_cross_entropy_bits(d1, d2)
op: entropy_bits(d1)
```

```record
stage: 78.10
lane: verified_goal_sibling_78_10
seed: 10
source: sampler
tool: lean
kind: value
tokens: 459
---
Let p=(2/13,4/13,4/13,3/13) and q=(1/4,1/2,1/8,1/8) be probability distributions, q dyadic. Find the cross-entropy H(p,q)=Σp_i·(−log₂q_i).
<|tool|>lean
import Mathlib
theorem t : -∑ i, (![2 / 13, 4 / 13, 4 / 13, 3 / 13] : Fin 4 → ℝ) i * Real.logb 2 ((![1 / 4, 1 / 2, 1 / 8, 1 / 8] : Fin 4 → ℝ) i) = 29 / 13 := by
  have h2 : ∀ k : ℕ, Real.logb 2 (2 ^ k) = k := fun (k : ℕ) => by
    rw [Real.logb_pow, Real.logb_self_eq_one one_lt_two, mul_one]
  have h3 : ∀ k : ℕ, Real.logb 2 ((2 ^ k)⁻¹) = -k := fun (k : ℕ) => by
    rw [Real.logb_inv, h2]
  simp only [Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.cons_val_zero, Matrix.cons_val_succ, add_zero]
  rw [show (1 / 4 : ℝ) = (2 ^ 2)⁻¹ by norm_num, show (1 / 2 : ℝ) = (2 ^ 1)⁻¹ by norm_num, show (1 / 8 : ℝ) = (2 ^ 3)⁻¹ by norm_num]
  simp only [h3]
  norm_num
<|/tool|>
<|A|>29/13<|/A|><|endoftext|>
```

**78.11.** Largest admitted record of seeds 1-400: seed 108, 273 trained tokens. Records: seed 108.

```lane
stage: 78.11
lane: verified_goal_sibling_78_11
tool: python
type: label
op: search('p₁=[0-9]+/[0-9]+ and q have q₀=[0-9]+, q₁=[0-9]+ [(]', q) => b78_kl_finite_ff_ii(n1, n2, n3, n4, n5, n6)
op: search('p₁=[0-9]+/[0-9]+ and q have q₀=[0-9]+/[0-9]+, q₁=[0-9]+/[0-9]+ [(]', q) => b78_kl_finite_ff_ff(n1, n2, n3, n4, n5, n6, n7, n8)
op: search('p₂=[0-9]+/[0-9]+ and q have q₀=[0-9]+/[0-9]+, q₁=[0-9]+/[0-9]+, q₂=[0-9]+/[0-9]+ [(]', q) => b78_kl_finite_fff_fff(n1, n2, n3, n4, n5, n6, n7, n8, n9, n10, n11, n12)
op: search('p₂=[0-9]+/[0-9]+ and q have q₀=[0-9]+/[0-9]+, q₁=[0-9]+/[0-9]+, q₂=[0-9]+ [(]', q) => b78_kl_finite_fff_ffi(n1, n2, n3, n4, n5, n6, n7, n8, n9, n10, n11)
op: search('p₂=[0-9]+/[0-9]+ and q have q₀=[0-9]+/[0-9]+, q₁=[0-9]+, q₂=[0-9]+/[0-9]+ [(]', q) => b78_kl_finite_fff_fif(n1, n2, n3, n4, n5, n6, n7, n8, n9, n10, n11)
op: search('p₂=[0-9]+/[0-9]+ and q have q₀=[0-9]+, q₁=[0-9]+/[0-9]+, q₂=[0-9]+/[0-9]+ [(]', q) => b78_kl_finite_fff_iff(n1, n2, n3, n4, n5, n6, n7, n8, n9, n10, n11)
op: search('p₃=[0-9]+/[0-9]+ and q have q₀=[0-9]+/[0-9]+, q₁=[0-9]+/[0-9]+, q₂=[0-9]+/[0-9]+, q₃=[0-9]+/[0-9]+ [(]', q) => b78_kl_finite_ffff_ffff(n1, n2, n3, n4, n5, n6, n7, n8, n9, n10, n11, n12, n13, n14, n15, n16)
op: search('p₃=[0-9]+/[0-9]+ and q have q₀=[0-9]+/[0-9]+, q₁=[0-9]+/[0-9]+, q₂=[0-9]+/[0-9]+, q₃=[0-9]+ [(]', q) => b78_kl_finite_ffff_fffi(n1, n2, n3, n4, n5, n6, n7, n8, n9, n10, n11, n12, n13, n14, n15)
op: search('p₃=[0-9]+/[0-9]+ and q have q₀=[0-9]+/[0-9]+, q₁=[0-9]+/[0-9]+, q₂=[0-9]+, q₃=[0-9]+/[0-9]+ [(]', q) => b78_kl_finite_ffff_ffif(n1, n2, n3, n4, n5, n6, n7, n8, n9, n10, n11, n12, n13, n14, n15)
op: search('p₃=[0-9]+/[0-9]+ and q have q₀=[0-9]+/[0-9]+, q₁=[0-9]+, q₂=[0-9]+/[0-9]+, q₃=[0-9]+/[0-9]+ [(]', q) => b78_kl_finite_ffff_fiff(n1, n2, n3, n4, n5, n6, n7, n8, n9, n10, n11, n12, n13, n14, n15)
op: search('p₃=[0-9]+/[0-9]+ and q have q₀=[0-9]+, q₁=[0-9]+/[0-9]+, q₂=[0-9]+/[0-9]+, q₃=[0-9]+/[0-9]+ [(]', q) => b78_kl_finite_ffff_ifff(n1, n2, n3, n4, n5, n6, n7, n8, n9, n10, n11, n12, n13, n14, n15)
```

```record
stage: 78.11
lane: verified_goal_sibling_78_11
seed: 108
source: sampler
tool: python
kind: value
tokens: 244
---
Let p have p₀=4/11, p₁=1/11, p₂=3/11, p₃=3/11 and q have q₀=2/13, q₁=2/13, q₂=5/13, q₃=4/13 (probability distributions). Decide whether the KL divergence D(p‖q)=Σp_i·log₂(p_i/q_i) is finite. Answer finite or infinite.
<|tool|>python
from fractions import Fraction
print('finite' if all(q_i > 0 for p_i, q_i in zip((Fraction(4, 11), Fraction(1, 11), Fraction(3, 11), Fraction(3, 11)), (Fraction(2, 13), Fraction(2, 13), Fraction(5, 13), Fraction(4, 13))) if p_i > 0) else 'infinite')
<|/tool|>
<|A|>finite<|/A|><|endoftext|>
```

**78.13.** Largest admitted record of seeds 1-400: seed 1, 196 trained tokens. Records: seed 1.

```lane
stage: 78.13
lane: verified_goal_sibling_78_13
tool: python
type: int
op: search('θ∈\\[[0-9/]+,[0-9/]+,[0-9/]+,[0-9/]+\\]', q) => b78_mle_index(n1, n2, n3, d1, n12)
op: b78_mle_index(n1, n2, n3, d1, n10)
```

```record
stage: 78.13
lane: verified_goal_sibling_78_13
seed: 1
source: sampler
tool: python
kind: value
tokens: 167
---
A coin shows k=6 heads in n=6 tosses. Candidates 0..3 are θ∈[1/5,2/5,3/5,4/5] in order. Find the index of the θ that maximises the likelihood L(θ)=θ^k(1−θ)^(n−k).
<|tool|>python
from fractions import Fraction
L = {i: t ** 6 * (1 - t) ** (6 - 6) for i, t in enumerate([Fraction(1, 5), Fraction(2, 5), Fraction(3, 5), Fraction(4, 5)], start=0)}
print(max(L, key=L.get))
<|/tool|>
<|A|>3<|/A|><|endoftext|>
```

**78.14.** Largest admitted record of seeds 1-400: seed 209, 188 trained tokens. Records: seed 209.

```lane
stage: 78.14
lane: verified_goal_sibling_78_14
tool: python
type: rational
op: search('θ=[0-9]+/[0-9]+ ', q) => b78_mse_f(n1, n2, d1, n6, n7, n8)
op: b78_mse_i(n1, d1, n5, n6, n7)
```

```record
stage: 78.14
lane: verified_goal_sibling_78_14
seed: 209
source: sampler
tool: python
kind: value
tokens: 159
---
An estimator T targets θ=5/2 and takes value x with probability P(x) over the pairs (x,P): (−2,3/5), (0,2/5). Find its mean squared error MSE=E[(T−θ)²].
<|tool|>python
from fractions import Fraction
pairs = ((-2, Fraction(3, 5)), (0, Fraction(2, 5)))
mean = sum(p * x for x, p in pairs)
print(sum(p * (x - mean) ** 2 for x, p in pairs) + (mean - Fraction(5, 2)) ** 2)
<|/tool|>
<|A|>293/20<|/A|><|endoftext|>
```

**78.15.** Largest admitted record of seeds 1-400: seed 205, 206 trained tokens. Records: seed 205.

```lane
stage: 78.15
lane: verified_goal_sibling_78_15
tool: python
type: int
op: search('λ=[0-9]+/[0-9]+,', q) and len(n) == 14 => b78_penalized_argmin_f(n1, d1, n13, n14)
op: search('λ=[0-9]+/[0-9]+,', q) and len(n) == 13 => b78_penalized_argmin_f(n1, d1, n12, n13)
op: search('λ=[0-9]+/[0-9]+,', q) and len(n) == 12 => b78_penalized_argmin_f(n1, d1, n11, n12)
op: search('λ=[0-9]+/[0-9]+,', q) and len(n) == 11 => b78_penalized_argmin_f(n1, d1, n10, n11)
op: search('λ=[0-9]+/[0-9]+,', q) and len(n) == 10 => b78_penalized_argmin_f(n1, d1, n9, n10)
op: search('λ=[0-9]+/[0-9]+,', q) and len(n) == 9 => b78_penalized_argmin_f(n1, d1, n8, n9)
op: search('λ=[0-9]+/[0-9]+,', q) and len(n) == 8 => b78_penalized_argmin_f(n1, d1, n7, n8)
op: search('λ=[0-9]+/[0-9]+,', q) and len(n) == 7 => b78_penalized_argmin_f(n1, d1, n6, n7)
op: search('λ=[0-9]+/[0-9]+,', q) and len(n) == 6 => b78_penalized_argmin_f(n1, d1, n5, n6)
op: len(n) == 14 => b78_penalized_argmin_i(n1, d1, n14)
op: len(n) == 13 => b78_penalized_argmin_i(n1, d1, n13)
op: len(n) == 12 => b78_penalized_argmin_i(n1, d1, n12)
op: len(n) == 11 => b78_penalized_argmin_i(n1, d1, n11)
op: len(n) == 10 => b78_penalized_argmin_i(n1, d1, n10)
op: len(n) == 9 => b78_penalized_argmin_i(n1, d1, n9)
op: len(n) == 8 => b78_penalized_argmin_i(n1, d1, n8)
op: len(n) == 7 => b78_penalized_argmin_i(n1, d1, n7)
op: len(n) == 6 => b78_penalized_argmin_i(n1, d1, n6)
```

```record
stage: 78.15
lane: verified_goal_sibling_78_15
seed: 205
source: sampler
tool: python
kind: value
tokens: 177
---
Models 0..3 have (loss,‖w‖²)=[(1/2,7), (7/2,3), (8,1), (3/2,3)]. With λ=3/2, find the index of the model minimising J=loss+λ·‖w‖².
<|tool|>python
from fractions import Fraction
J = {i: loss + Fraction(3, 2) * w2 for i, (loss, w2) in enumerate([(Fraction(1, 2), 7), (Fraction(7, 2), 3), (8, 1), (Fraction(3, 2), 3)], start=0)}
print(min(J, key=J.get))
<|/tool|>
<|A|>3<|/A|><|endoftext|>
```

**78.16.** Largest admitted record of seeds 1-400: seed 13, 119 trained tokens. Records: seed 13.

```lane
stage: 78.16
lane: verified_goal_sibling_78_16
tool: python
type: rational
op: len(n) == 7 => b78_preactivation(d1, d2, n7)
op: len(n) == 5 => b78_preactivation(d1, d2, n5)
```

```record
stage: 78.16
lane: verified_goal_sibling_78_16
seed: 13
source: sampler
tool: python
kind: value
tokens: 90
---
Let w=[1,−2,−1], x=[−2,−1,−2], b=−3. Find the pre-activation z=w·x+b.
<|tool|>python
import sympy
print(sympy.Matrix([1, -2, -1]).dot(sympy.Matrix([-2, -1, -2])) - 3)
<|/tool|>
<|A|>−1<|/A|><|endoftext|>
```

**78.17.** Largest admitted record of seeds 1-400: seed 9, 177 trained tokens. Records: seed 9.

```lane
stage: 78.17
lane: verified_goal_sibling_78_17
tool: python
type: rational
op: b78_brier_score(d1, d2)
```

```record
stage: 78.17
lane: verified_goal_sibling_78_17
seed: 9
source: sampler
tool: python
kind: value
tokens: 150
---
A forecaster gives probability p and observes outcome y∈{0,1} on (p,y)=[(7/10,0);(3/8,1)]. Find the Brier score B=Σ(p_j−y_j)²/N.
<|tool|>python
from fractions import Fraction
import sympy
forecasts = [(Fraction(7, 10), 0), (Fraction(3, 8), 1)]
print(sympy.Rational(sum((p - y) ** 2 for p, y in forecasts), len(forecasts)))
<|/tool|>
<|A|>1,409/3,200<|/A|><|endoftext|>
```

**79.10.** Largest admitted record of seeds 1-400: seed 7, 107 trained tokens. Records: seed 7.

```lane
stage: 79.10
lane: verified_goal_sibling_79_10
tool: python
type: rational
op: search('x→[0-9]+/[0-9]+·x', q) => b79_power_ratio_f(n1, n2, n3)
op: b79_power_ratio_i(n1, n2)
```

```record
stage: 79.10
lane: verified_goal_sibling_79_10
seed: 7
source: sampler
tool: python
kind: value
tokens: 81
---
Q scales as Q∝x^6. Under x→7/10·x, find the ratio Q(kx)/Q(x).
<|tool|>python
import sympy
print(sympy.Rational(7, 10) ** 6)
<|/tool|>
<|A|>117,649/1,000,000<|/A|><|endoftext|>
```

**79.11.** Largest admitted record of seeds 1-400: seed 102, 174 trained tokens. Records: seed 102.

```lane
stage: 79.11
lane: verified_goal_sibling_79_11
tool: python
type: label
op: search('the sum Q', q) => b79_sum_dimensionless(n1, n2, n3, n4, n5, n6, n7, n8)
op: search('the product Q', q) => b79_product_dimensionless(n1, n2, n3, n4, n5, n6, n7, n8)
```

```record
stage: 79.11
lane: verified_goal_sibling_79_11
seed: 102
source: sampler
tool: python
kind: value
tokens: 145
---
q₁ has M=−1, L=−2, T=3, Θ=0; q₂ has M=−1, L=−2, T=3, Θ=0. Decide whether the product Q=q₁·q₂ is dimensionless. Answer dimensionless or not_dimensionless.
<|tool|>python
print('dimensionless' if tuple(a + b for a, b in zip((-1, -2, 3, 0), (-1, -2, 3, 0))) == (0, 0, 0, 0) else 'not_dimensionless')
<|/tool|>
<|A|>not_dimensionless<|/A|><|endoftext|>
```

**79.12.** Largest admitted record of seeds 1-400: seed 37, 119 trained tokens. Records: seed 37.

```lane
stage: 79.12
lane: verified_goal_sibling_79_12
tool: python
type: rational
degenerate: search(' c=0,', q) or search('S=0[.]', q)
op: search('r_in=[0-9]+/[0-9]+,', q) and search(' c=[0-9]+/[0-9]+,', q) => b79_tank_rate_ffi(n1, n2, n3, n4, n5)
op: search('r_in=[0-9]+/[0-9]+,', q) => b79_tank_rate_fii(n1, n2, n3, n4)
op: search(' c=[0-9]+/[0-9]+,', q) => b79_tank_rate_ifi(n1, n2, n3, n4)
op: b79_tank_rate_iii(n1, n2, n3)
```

```record
stage: 79.12
lane: verified_goal_sibling_79_12
seed: 37
source: sampler
tool: python
kind: value
tokens: 90
---
A tank obeys dS/dt=r_in−c·S with r_in=11/2, c=1/4, S=10. Find dS/dt.
<|tool|>python
import sympy
print(sympy.Rational(11, 2) - sympy.Rational(1, 4) * 10)
<|/tool|>
<|A|>3<|/A|><|endoftext|>
```

**79.13.** Largest admitted record of seeds 1-400: seed 268, 103 trained tokens. Records: seed 268.

```lane
stage: 79.13
lane: verified_goal_sibling_79_13
tool: python
type: rational
degenerate: search('k=1 ', q)
op: search('k=[0-9]+/[0-9]+ ', q) and search('mg=[0-9]+/[0-9]+[.]', q) => b79_spring_extension_ff(n1, n2, n3, n4)
op: search('k=[0-9]+/[0-9]+ ', q) => b79_spring_extension_fi(n1, n2, n3)
op: search('mg=[0-9]+/[0-9]+[.]', q) => b79_spring_extension_if(n1, n2, n3)
op: b79_spring_extension_ii(n1, n2)
```

```record
stage: 79.13
lane: verified_goal_sibling_79_13
seed: 268
source: sampler
tool: python
kind: value
tokens: 74
---
At equilibrium, k·x=mg with k=1/2 and mg=441/10. Find x.
<|tool|>python
import sympy
print(sympy.Rational(441, 10) / sympy.Rational(1, 2))
<|/tool|>
<|A|>441/5<|/A|><|endoftext|>
```

**79.14.** Largest admitted record of seeds 1-400: seed 232, 168 trained tokens. Records: seed 232.

```lane
stage: 79.14
lane: verified_goal_sibling_79_14
tool: python
type: rational
op: b79_sensitivity(d1, d2)
```

```record
stage: 79.14
lane: verified_goal_sibling_79_14
seed: 232
source: sampler
tool: python
kind: value
tokens: 139
---
Q depends on parameters with exponents e=[−3,−2,−3]. Under fractional shifts d=[−1/25,−1/100,−1/100], find the first-order relative change σ=Σe_i·d_i.
<|tool|>python
from fractions import Fraction
import sympy
print(sympy.Matrix([-3, -2, -3]).dot(sympy.Matrix([Fraction(-1, 25), Fraction(-1, 100), Fraction(-1, 100)])))
<|/tool|>
<|A|>17/100<|/A|><|endoftext|>
```

**79.15.** Largest admitted record of seeds 1-400: seed 288, 170 trained tokens. Records: seed 288.

```lane
stage: 79.15
lane: verified_goal_sibling_79_15
tool: python
type: rational
op: len(n) == 10 => b79_inverse_square_predict(d1, n10)
op: len(n) == 9 => b79_inverse_square_predict(d1, n9)
op: len(n) == 8 => b79_inverse_square_predict(d1, n8)
op: len(n) == 7 => b79_inverse_square_predict(d1, n7)
op: len(n) == 6 => b79_inverse_square_predict(d1, n6)
```

```record
stage: 79.15
lane: verified_goal_sibling_79_15
seed: 288
source: sampler
tool: python
kind: value
tokens: 141
---
A model has I·r²=C for data (r,I)=[(4,45/8),(8,45/32),(10,9/10)]. Predict I at r=12.
<|tool|>python
from fractions import Fraction
data = [(4, Fraction(45, 8)), (8, Fraction(45, 32)), (10, Fraction(9, 10))]
print(Fraction(sum(I * r ** 2 for r, I in data), len(data) * 12 ** 2))
<|/tool|>
<|A|>5/8<|/A|><|endoftext|>
```

## 4. None lanes

Counts are over seeds 1-400, difficulty 1.0, at `06e6f2e` (`ignored/spec03/w-vb76/census.md`, which also holds the
old-stage table and the stage-pair overlap).

**The 33 old stages** (76.1-76.8, 77.1-77.8, 78.1-78.9, 79.1-79.8). Each question is a generated frame around a
data record (`Use exact finite checks on the ratio instance lam=1/4, models (loss,|w|^2)=[(4,7),(7,6)] to close
regularized risk.`). 32 of the 33 hold no request (0/400 draws with find, determine, decide, classify, predict or
"what is"); 23 answer with a label the question never names (`dy=`, `classes=`, `xt=`, `mse=`, `brier=`), so a record
would predict an unasked field (ruling 4). Each old stage except 77.1 has a sibling stage of the same builder family
that asks for the quantity by name; at the same seed the label-stripped answers are equal on 400/400 draws for
76.1/76.9, 76.3/76.11, 76.5/76.13, 76.7/76.15, 77.5/77.12, 78.5/78.15, 78.6/78.16, 79.3/79.11 and 79.5/79.13 (the
per-pair counts of the rest are in census.md). The records are on the siblings. The two old stages a reader could answer as
written are still none: 79.7 ("…validate the construction data (r,I)=[…]; predict r=2.") is 79.15's instance on
393/400 seeds, with a frame of unrelated words; 77.1 (`round_half_up(17.14175, dp=0)`, a TERM question) has no
sibling, and the kept Python API has no rounding: `quantize` and every `ROUND_*` mode are dropped by the manifest
(R-9: a canonical program rounds nothing), and a Lean statement of half-up rounding to a decimal place is the
arithmetic shadow of §6.1.

**76.10** (`verified_goal_sibling_76_10`). "y satisfies y'+(b)y=r(x), where r=q′+(b)q for q with coefficients … plus a
homogeneous term C·e^(−bx) with C=… Find y(0)." The question hands over the solution y = q + C·e^(−bx), so y(0) =
c₀ + C, the sum of two stated numbers, on 400/400 draws. The ODE is never used.

**76.12** (`verified_goal_sibling_76_12`). The eigenvalues are written `-1,1;0,1 (each real, or
[re_num,re_den,im_num,im_den] complex)`: the question does not say whether `-1,1` is one eigenvalue −1/1 or two real
eigenvalues. The two readings give different verdicts on 63/400 draws, so the system verdict is not a function of
the question (an unstated rule).

**77.10** (`verified_goal_sibling_77_10`). "Attempt k halvings … Decide whether the starting bracket has a sign
change." The halving count decides the verdict: every draw with 0 halvings is `no_sign_change` (128/128) and every
draw with 2 or 3 halvings is `sign_change` (272/272). A record would learn the tell, not the sign test.

**77.13** (`verified_goal_sibling_77_13`). "Decide whether the difference quotient Δf/h is defined. If not, give
undefined; if so, give D." The generator draws a forward (100), backward (95) or centred (113) quotient, and 0/400
questions name the rule. On 195 of the 308 draws with h ≠ 0 the three rules give different values: the trace shape
is a hidden choice (PRETRAINING CONTRACT). The h = 0 draws (92) are `undefined` by the literal `h=0`.

**77.15** (`verified_goal_sibling_77_15`). "Approximate sqrt(N) starting from the bracket [a,b]. Take 1 bisection
halving, then 1 Newton step from x₀=…, and check the result against tolerance tol=…. Find the Newton estimate x₁."
The bracket, the halving and the tolerance never reach x₁ = x₀ − (x₀² − N)/(2x₀): data the answer does not use
(D-37), which a record must either drop (an ungrounded question number) or carry as dead code.

**78.12** (`verified_goal_sibling_78_12`). Mutual information of a bijection with uniform mass: the template fixes
the answer (the template over {0..1} gives `1` on 209/209 draws, the one over {0..2} gives `3/2` on 191/191); 20
distinct instances.

**78.18** (`verified_goal_sibling_78_18`). "For the threshold class H={x: x≥t} … Find the VC dimension VC(H)." The
class decides the answer: `{x: x≥t}` gives 1 (205/205), `{x: a≤x≤b}` gives 2 (195/195). The sample points and
labelings never change it.

**78.19** (`verified_goal_sibling_78_19`). "Let p=(1/2,1/2) (dyadic). Find H(p). Also θ∈[…] … Find the index…": p is
(1/2,1/2) on 400/400 draws, so the H field is the constant `1`; the index field is 78.13's question.

**79.9** (`verified_goal_sibling_79_9`). Two sets of dimension vectors; the answer reads only d₁ and d₂. u₁ and u₂
("their product's own dimension vector is not asked here") are decoys (D-37) on 400/400 draws.

**79.16** (`verified_goal_sibling_79_16`). "dS/dt=4-1/2*2; [q]=(0,1,−2,0)*[q]^-1; e=[2,2], d=[3/100,1/50]; Q~x^2,
x→2·x. Find net=dS/dt and scale=Q(kx)/Q(x)." `[q]`, e and d are never asked (D-37) on 400/400 draws.
## 5. Contract check

Per record lane, over the AFTER admission of seeds 1-400 (`ignored/spec03/w-vb76/after8`, at 3f2124b): admitted rows, distinct DSL answers, distinct instances (D-83 `instance_key`: the scratchpad with names renamed, plus the answer), distinct number tuples of the question, the modal answer and its share, and the leak (rows whose answer numbers, labels stripped and signs dropped, are all numbers of the question). No lane has fewer than 7 instances; two verdict lanes have a modal share over 50% with 2 answers (78.11 `finite` 51%, 79.11 `dimensionless` 51%). Every leak over 10% is explained in the lane's coverage note: a coincidence of small values or the index false positive, never a copy of the asked value.

| stage | tool | rows | answers | instances | question tuples | modal | modal share | leak |
|---|---|---|---|---|---|---|---|---|
| 76.9 | lean | 400 | 70 | 343 | 304 | `4` | 6% | 97/400 |
| 76.11 | lean | 400 | 44 | 322 | 172 | `0` | 10% | 115/400 |
| 76.13 | lean | 131 | 4 | 79 | 79 | `unstable, inconclusive` | 34% | 0/131 |
| 76.14 | lean | 400 | 260 | 388 | 373 | `[0, 0]` | 2% | 83/400 |
| 76.15 | lean | 400 | 376 | 400 | 400 | `1` | 1% | 6/400 |
| 76.16 | lean | 287 | 54 | 282 | 267 | `0, stable, unstable` | 13% | 124/287 |
| 77.9 | python | 277 | 80 | 234 | 183 | `defined, rho=1/300` | 6% | 0/277 |
| 77.11 | lean | 400 | 217 | 270 | 235 | `zero_derivative` | 26% | 6/400 |
| 77.12 | python | 400 | 82 | 368 | 146 | `−2` | 9% | 79/400 |
| 77.14 | lean | 400 | 150 | 331 | 256 | `undefined` | 28% | 41/400 |
| 78.10 | lean | 400 | 71 | 188 | 188 | `7/4` | 28% | 4/400 |
| 78.11 | python | 400 | 2 | 340 | 340 | `finite` | 51% | 0/400 |
| 78.13 | python | 400 | 4 | 141 | 141 | `0` | 36% | 379/400 |
| 78.14 | python | 400 | 140 | 367 | 352 | `3` | 4% | 18/400 |
| 78.15 | python | 400 | 4 | 400 | 400 | `1` | 38% | 312/400 |
| 78.16 | python | 400 | 61 | 397 | 392 | `7` | 6% | 53/400 |
| 78.17 | python | 400 | 135 | 328 | 328 | `281/800` | 2% | 0/400 |
| 79.10 | python | 400 | 259 | 328 | 274 | `125/343` | 1% | 0/400 |
| 79.11 | python | 400 | 2 | 215 | 128 | `dimensionless` | 51% | 0/400 |
| 79.12 | python | 381 | 102 | 331 | 331 | `1` | 5% | 56/381 |
| 79.13 | python | 352 | 131 | 202 | 202 | `20` | 5% | 1/352 |
| 79.14 | python | 400 | 52 | 393 | 373 | `−3/50` | 6% | 4/400 |
| 79.15 | python | 400 | 58 | 393 | 393 | `5/2` | 5% | 0/400 |

The trace shape is fixed by the question in every lane: the op line is picked by the question's text and number count, and each op has one statement form (Lean) or programs of one shape family per emitter (Python, the program may vary by the draw key). The verdict lanes state their rule in the question (76.13, 76.16: the sign of g′; 77.11: f′(x₀) = 0; 77.14: f(x) = 0; 78.11: the definition of D(p‖q); 79.11: the sum or the product).

## 6. Conventions

- Numbers come from the transcriber (`nN`), structures from `dN`, the prose function head `f(x)=… on [a,b]` and the
  prose values `C=…`, `x0=…` from `eN`. A lane whose count of numbers varies (78.15: 2 to 4 models; 79.15: 2 to 3
  points; 77.12: an interval with fractions) has one op line per count (`len(n) == K`): an op line takes no negative
  reference.
- The Lean statements hold every question number (L30/L31): the `1` of `1-D` in 76.13 is `wording: 1`; the `2` of
  `2-vector`, the `1` of `k+1` and the `0` of `x_0` in 76.14, and the `0` of `g(equilibrium)=0` in 76.13 and 76.16,
  are checked by the op (`_expect`) and stated.
- A Python program writes no number the question does not state (N-35); a number it assumes is `Prog.consumed`: the
  `0` and `1` of 78.17's outcome set y∈{0,1}, the `0` of 78.13's `Candidates 0..3` and 78.15's `Models 0..1`.
- A verdict whose branch the question decides by a literal (77.9 `Given f(x)=0`, 77.13 `h=0`) is excluded, not
  recorded: the program would branch on two literals (N-35).
- Reader gap: a minus right after `(ascending powers) ` reads as a binary minus (`transcribe.py`), so the first
  coefficient loses its sign (76.13 160/400, 76.16 113/400 draws). Those draws are excluded by
  `exclude: search('powers[)] -', q)`; the op would also refuse them (`g(e) ≠ 0`).

## 7. Open questions for the maintainer

- 77.11 and 77.14 write f in place three times in the value outcome (§2), so both outcomes share one binder shape.
  STYLE §5.2 (the names rule) makes a named object used two or more times a binder with a defining hypothesis. The
  two rules disagree here; this file follows outcome parity, as W-VB72 did for 72.18. The cost is up to 24 (77.11)
  and 69 (77.14) trained tokens at the lane maximum (77.11 max 290, 77.14 max 433). A ruling would settle which rule wins for verdict lanes.

- 77.9, 77.11 and 77.14 answer `defined, rho=…`, `regular, x1=…` and `defined, kappa=…`. The question asks to decide
  and then give the value; the label word (`defined`, `regular`) is not the question's. The records do not carry the
  label: the Python response is ρ, and the Lean statements weight `≠` and the value. The DSL answer still carries
  it (§8 B-3).

## 8. Requirements and defects

Question and answer defects found here, for the repair queue (generators are not edited by this work, R1). Counts
over seeds 1-400.

| id | stage, lane | defect | count | example (seed 1 unless named) |
|---|---|---|---|---|
| B-1 | 76.1-76.8, 77.1-77.8, 78.1-78.9, 79.1-79.8 (`verified_goal_breadth`) | the frame holds no request and the answer label is not the question's (unasked field, ruling 4) | 32 stages with 0/400 requests; 23 with a label named on 0/400 | 78.5: `Use exact finite checks on the ratio instance lam=1/4, models (loss,\|w\|^2)=[(4,7),(7,6)] to close regularized risk.` → `model=0` |
| B-2 | 77.1 `verified_goal_77_1` | no sibling stage asks for the rounding by name | 400/400 | `Compute the certified result from the construction case round_half_up(17.14175, dp=0) in rounding and sig figs.` → `17` |
| B-3 | 77.9, 77.11, 77.14 (and 77.2, 77.4, 77.7) | the DSL answer prepends a verdict word the question does not use (`defined, rho=`, `regular, x1=`, `defined, kappa=`); the question asks for ρ, x₁ or κ | 77.9 277/400, 77.11 296/400, 77.14 288/400 | 77.11: `… if not, give the one Newton step x₁.` → `regular, x1=−49/20` |
| B-4 | 76.10 | the answer is c₀ + C, two stated numbers; the ODE is not used | 400/400 | `… q with coefficients (ascending powers) -3,0,3, … C=1. … Find y(0).` → `−2` |
| B-5 | 76.12 | the eigenvalue encoding `a,b;c,d (each real, or [re_num,re_den,im_num,im_den] complex)` has two readings | 63/400 draws where they disagree | `eigenvalues -1,1;0,1` → `unstable, stable, unstable` |
| B-6 | 76.13 | the template with one equilibrium (three coefficients) always answers `inconclusive` | 186/186 | `coefficients (ascending powers) -18,-12,-2 and equilibria -3` → `inconclusive` |
| B-7 | 77.10 | the halving count decides the verdict | 128/128 (0 halvings), 272/272 | `Attempt 2 halvings …` → `sign_change, bracket=(3, 7/2)` |
| B-8 | 77.13 (and 77.6) | the difference rule (forward, backward, centred) is drawn and not stated | 195 of 308 draws with h ≠ 0 disagree across rules | `c₀=−5, c₁=1, c₂=2, c₃=2, x=−2, h=1` → `defined, D=29` (backward) |
| B-9 | 77.9 | `Given f(x)=0` decides `rel_undefined` by a literal | 123/400 | seed with `Given f(x)=0,` → `rel_undefined` |
| B-10 | 77.15, 79.9, 79.16 | data the answer never reads (D-37): the bracket, halving and tolerance; u₁, u₂; `[q]`, e, d | 400/400 each | 79.16: `dS/dt=4-1/2*2; [q]=(0,1,−2,0)*[q]^-1; e=[2,2], d=[3/100,1/50]; …` → `net=3, scale=4` |
| B-11 | 78.12, 78.18, 78.19 | the template fixes the answer (78.12, 78.18); a constant field (78.19 H=1) | 209/209 + 191/191; 205/205 + 195/195; 400/400 | 78.19: `Let p=(1/2,1/2) (dyadic). Find H(p). …` → `H=1, i=2` |
| B-12 | 79.12, 79.13 | an instance that copies a given: `S=0` gives dS/dt = r_in; `k=1` gives x = mg | 19/400; 48/400 | 79.13: `k=1 and mg=98/5` → `98/5` |
| B-13 | transcriber, 76.13, 76.16 | a minus right after `(ascending powers) ` reads as binary, so the first coefficient loses its sign | 160/400; 113/400 | `coefficients (ascending powers) -4,-8,-5,-1` reads 4 |
| B-14 | `compile._unify` (not a generator), 78.15, 79.15 | a tuple column with an integer and a fraction was refused; FIXED at 3f2124b (W-API2) | 145/400; 319/400 | `(r,I)=[(5,12/5),(1,60),(3,20/3)]` |

The lanes exclude B-6, B-9, B-12 and B-13 draws by predicate (`exclude:` or `degenerate:`). B-14 is fixed on main
(3f2124b): 78.15 and 79.15 admit all 400 draws.

## 9. What this file does not verify

- That 76.15's statement form, `(fun t => K / (1 + C * Real.exp (-(r * t)))) 0 = P₀`, is the one a Mathlib user
  writes for "find C": it names the curve and the condition, and its proof is `norm_num` on `Real.exp 0`.
- The trained-token counts of a future SmolLM2 tokenizer change; the counts here are the run's tokenizer at
  `06e6f2e`.
- B-5's 63/400 uses one natural pair of readings; another reading could disagree on more draws.
