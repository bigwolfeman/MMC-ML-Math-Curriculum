# Optimization Theory Trace Design

These are handcrafted target patterns, not generated samples. They define the trace grammar for Stages 65-70.

Design rule: question diversity may vary, trace language should stay canonical. Prefer symbolic gates, small ledgers, exact arithmetic, and short result lines. Avoid prose explanations inside traces.

## Shared Trace Atoms

Use these atom shapes repeatedly:

```text
<|0|> obj=f(x), D=...
<|1|> gate: ...
<|2|> C={...}
<|3|> f(a)=...
<|4|> opt=...
```

```text
<|0|> feasible: ...
<|1|> stationarity: ...
<|2|> dual: ...
<|3|> slack: ...
<|4|> opt
```

```text
<|0|> state=s, action=a
<|1|> V=...
<|2|> Q(...)=...
<|3|> argmax=...
```

All examples use wrapped step tokens normally in generated data. The examples below are short enough not to wrap.

## Stage 65: Optimization Foundations

### 65.1 Objective and Domain Gates

Canonical trace:

```text
Find the minimum of $f(x)=1/(x-2)$ over $D={0,1,3}$.
<|S|>
<|0|> obj=f(x)=1/(x-2)
<|1|> D={0,1,3}
<|2|> gate: x!=2
<|3|> f(0)=-1/2
<|4|> f(1)=-1
<|5|> f(3)=1
<|6|> min=-1 at x=1
<|/S|>
<|A|>
-1 at x=1
<|/A|>
```

Variants:
- empty domain after gate: answer `no feasible x`
- singleton domain: no comparison ladder
- root domain: `gate: x>=c`
- open endpoint: `gate: x in (a,b), endpoint not in D`

### 65.2 Finite Candidate Optimization

Canonical trace:

```text
Maximize $f(x)=x^2-6x$ over $x in {-2,0,3,5}$.
<|S|>
<|0|> D={-2,0,3,5}
<|1|> f(-2)=16
<|2|> f(0)=0
<|3|> f(3)=-9
<|4|> f(5)=-5
<|5|> max=16 at x=-2
<|/S|>
<|A|>
16 at x=-2
<|/A|>
```

Variants:
- tie: `argmax={a,b}`
- all negative values
- zero objective value included
- rational candidate set

### 65.3 Quadratic Vertex Optimization

Canonical trace:

```text
Find the minimum of $f(x)=2x^2-12x+23$.
<|S|>
<|0|> f(x)=2x^2-12x+23
<|1|> a=2>0
<|2|> x_v=-b/(2a)=12/4=3
<|3|> f(3)=2(9)-36+23
<|4|> f(3)=5
<|5|> min=5 at x=3
<|/S|>
<|A|>
5 at x=3
<|/A|>
```

Variants:
- maximum for `a<0`
- vertex outside interval: compare endpoints
- complete-square form: `f=a(x-h)^2+k`
- `a=0` reroutes to linear/monotone gate

### 65.4 Boundary vs Interior

Canonical trace:

```text
Minimize $f(x)=x^3-3x$ on $[-2,3]$.
<|S|>
<|0|> D=[-2,3]
<|1|> f'(x)=3x^2-3
<|2|> f'(x)=0 -> x=-1,1
<|3|> C={-2,-1,1,3}
<|4|> f(-2)=-2
<|5|> f(-1)=2
<|6|> f(1)=-2
<|7|> f(3)=18
<|8|> min=-2 at x=-2,1
<|/S|>
<|A|>
-2 at x=-2,1
<|/A|>
```

Variants:
- open interval excludes one or both endpoints
- no critical points in domain
- repeated critical point
- compare max instead of min

### 65.5 Monotonicity Optimization

Canonical trace:

```text
Maximize $f(x)=4x-7$ on $[-3,5]$.
<|S|>
<|0|> D=[-3,5]
<|1|> f'(x)=4>0
<|2|> increasing on D
<|3|> max at x=5
<|4|> f(5)=13
<|/S|>
<|A|>
13 at x=5
<|/A|>
```

Variants:
- decreasing: choose left endpoint for max
- constant: every point optimal
- piecewise derivative sign: split intervals
- open endpoint: `sup`, not `max`

### 65.6 Optimization Assembly I

Canonical trace:

```text
Minimize $f(x)=x^2+2/x$ over $x in {1,2,4}$.
<|S|>
<|0|> obj=f(x)=x^2+2/x
<|1|> D={1,2,4}
<|2|> gate: x!=0
<|3|> C={1,2,4}
<|4|> f(1)=3
<|5|> f(2)=5
<|6|> f(4)=33/2
<|7|> min=3 at x=1
<|/S|>
<|A|>
3 at x=1
<|/A|>
```

Variants:
- domain filter removes a candidate
- finite candidates plus endpoint candidates
- tie after comparison
- infeasible after gates

## Stage 66: Convex Optimization

### 66.1 Convex Set Membership

Canonical trace:

```text
Check if $z=(3,2)$ is in the box $1<=x<=4, -1<=y<=2$.
<|S|>
<|0|> D=[1,4]x[-1,2]
<|1|> z=(3,2)
<|2|> 1<=3<=4
<|3|> -1<=2<=2
<|4|> z in D
<|/S|>
<|A|>
in D
<|/A|>
```

Variants:
- halfspace: `a^T x<=b`
- segment convex-combination: `z=t x+(1-t)y`
- outside one coordinate
- polytope with two or three linear gates

### 66.2 Convex Function Gates

Canonical trace:

```text
Classify $f(x)=3x^2-6x+1$ as convex or not.
<|S|>
<|0|> f''(x)=6
<|1|> 6>=0
<|2|> convex
<|/S|>
<|A|>
convex
<|/A|>
```

Variants:
- affine: `f''=0 -> convex`
- concave quadratic: `f''<0 -> not convex`
- separable 2D Hessian diagonal
- domain-restricted convexity

### 66.3 First-Order Optimality

Canonical trace:

```text
Minimize convex $f(x)=x^2-8x+19$ over $R$.
<|S|>
<|0|> f''(x)=2>=0
<|1|> f'(x)=2x-8
<|2|> 2x-8=0 -> x=4
<|3|> convex + f'(4)=0 -> global min
<|4|> f(4)=3
<|/S|>
<|A|>
3 at x=4
<|/A|>
```

Variants:
- boundary-only optimum on interval
- no stationary point
- 2D separable gradient zero
- flat interval of optima

### 66.4 Subgradient Lite

Canonical trace:

```text
Minimize $f(x)=|x-3|+2$.
<|S|>
<|0|> f(x)=|x-3|+2
<|1|> subgrad |x-3| at x=3 is [-1,1]
<|2|> 0 in [-1,1]
<|3|> x*=3
<|4|> f(3)=2
<|/S|>
<|A|>
2 at x=3
<|/A|>
```

Variants:
- hinge `max(0, ax+b)`
- weighted absolute value
- subgradient interval excludes zero
- kink plus interval boundary

### 66.5 Projection Onto Convex Sets

Canonical trace:

```text
Project $x=17/3$ onto $[1,4]$.
<|S|>
<|0|> D=[1,4]
<|1|> x=17/3
<|2|> 17/3>4
<|3|> Pi_D(x)=4
<|4|> d=17/3-4=5/3
<|/S|>
<|A|>
4
<|/A|>
```

Variants:
- projection inside interval: unchanged
- box projection coordinate-wise
- projection onto line by dot formula
- projection onto hyperplane with residual normal

### 66.6 Convex Optimization Assembly

Canonical trace:

```text
Minimize $f(x,y)=x^2+y^2-4x+2y$ over $R^2$.
<|S|>
<|0|> H=[[2,0],[0,2]]
<|1|> H psd
<|2|> grad f=(2x-4,2y+2)
<|3|> grad f=0 -> (x,y)=(2,-1)
<|4|> convex + grad=0 -> opt
<|5|> f(2,-1)=-5
<|/S|>
<|A|>
-5 at (2,-1)
<|/A|>
```

Variants:
- constrained to box with projection/boundary gate
- affine objective over convex compact set
- PSD but singular Hessian
- multiple minimizers

## Stage 67: Constrained Optimization and Duality

### 67.1 Equality Constraints / Lagrange Multipliers

Canonical trace:

```text
Minimize $x^2+y^2$ subject to $x+y=6$.
<|S|>
<|0|> g=x+y-6=0
<|1|> L=x^2+y^2+lambda(x+y-6)
<|2|> 2x+lambda=0
<|3|> 2y+lambda=0
<|4|> x=y
<|5|> x+y=6 -> x=y=3
<|6|> f(3,3)=18
<|/S|>
<|A|>
18 at (3,3)
<|/A|>
```

Variants:
- maximize/minimize on circle with several candidates
- degenerate constraint gradient
- two equality constraints
- candidate verification after solving

### 67.2 Inequality Constraints / KKT Gates

Canonical trace:

```text
Minimize $f(x)=(x-5)^2$ subject to $x<=3$.
<|S|>
<|0|> g=x-3<=0
<|1|> L=(x-5)^2+lambda(x-3)
<|2|> dL/dx=2(x-5)+lambda=0
<|3|> active: x=3
<|4|> 2(3-5)+lambda=0
<|5|> lambda=4
<|6|> lambda>=0
<|7|> f(3)=4
<|/S|>
<|A|>
x=3, min=4
<|/A|>
```

Variants:
- inactive constraint: `lambda=0`
- infeasible constraint set
- complementary slackness fail
- two inequality gates

### 67.3 Linear Programming Vertices

Canonical trace:

```text
Maximize $3x+2y$ with $x>=0,y>=0,x+y<=6,x<=4$.
<|S|>
<|0|> vertices={(0,0),(4,0),(0,6),(4,2)}
<|1|> z(0,0)=0
<|2|> z(4,0)=12
<|3|> z(0,6)=12
<|4|> z(4,2)=16
<|5|> max=16 at (4,2)
<|/S|>
<|A|>
16 at (4,2)
<|/A|>
```

Variants:
- unbounded ray
- infeasible halfspaces
- multiple optimal vertices
- minimization form

### 67.4 Dual Bounds

Canonical trace:

```text
For primal min $3x+4y$ with $x+y>=5,x,y>=0$, certify lower bound 15.
<|S|>
<|0|> y_dual=3
<|1|> y_dual>=0
<|2|> y_dual(1,1)=(3,3)<=(3,4)
<|3|> dual feasible
<|4|> bound=5*3=15
<|5|> primal obj>=15
<|/S|>
<|A|>
lower bound 15
<|/A|>
```

Variants:
- dual infeasible certificate rejected
- upper bound for primal max
- exact rational dual variable
- matching primal value in next substage

### 67.5 Strong Duality Lite

Canonical trace:

```text
Show optimality for primal min $3x+4y$, $x+y>=5$, $x,y>=0$ at $(5,0)$.
<|S|>
<|0|> primal feasible: 5+0>=5
<|1|> primal value=3*5+4*0=15
<|2|> dual y=3
<|3|> y>=0, (3,3)<=(3,4)
<|4|> dual value=5*3=15
<|5|> primal=dual=15
<|6|> opt=15
<|/S|>
<|A|>
15
<|/A|>
```

Variants:
- rational matching values
- reject if primal infeasible
- reject if dual constraint fails
- multiple primal optima

### 67.6 Constrained Optimization Assembly

Canonical trace:

```text
Minimize $(x-2)^2+(y-1)^2$ with $x+y=5$ and $x>=0,y>=0$.
<|S|>
<|0|> g=x+y-5=0
<|1|> L=(x-2)^2+(y-1)^2+lambda(x+y-5)
<|2|> 2x-4+lambda=0
<|3|> 2y-2+lambda=0
<|4|> x-y=1
<|5|> x+y=5 -> (x,y)=(3,2)
<|6|> feasible: 3>=0,2>=0
<|7|> f(3,2)=2
<|/S|>
<|A|>
2 at (3,2)
<|/A|>
```

Variants:
- candidate violates inequality
- boundary active plus equality
- compare multiple KKT candidates
- dual certificate plus candidate

## Stage 68: Discrete and Combinatorial Optimization

### 68.1 Greedy Choice Gates

Canonical trace:

```text
Pick max non-overlapping intervals: $A=[0,2],B=[1,4],C=[3,5],D=[5,7]$.
<|S|>
<|0|> sort by end: A,C,D,B
<|1|> take A, end=2
<|2|> C.start=3>=2 -> take C
<|3|> D.start=5>=5 -> take D
<|4|> count=3
<|/S|>
<|A|>
A,C,D
<|/A|>
```

Variants:
- greedy fail for coin system
- tied ending times
- empty interval set
- independence gate for matroid-like examples

### 68.2 Shortest Path Optimization

Canonical trace:

```text
Find shortest path from A to D with edges A-B:2, A-C:5, B-C:1, B-D:4, C-D:1.
<|S|>
<|0|> dist(A)=0
<|1|> relax A: B=2,C=5
<|2|> fix B=2
<|3|> relax B: C=3,D=6
<|4|> fix C=3
<|5|> relax C: D=4
<|6|> dist(D)=4
<|/S|>
<|A|>
4
<|/A|>
```

Variants:
- negative edge triggers Bellman-Ford path
- unreachable target
- equal shortest paths
- negative cycle certificate in tiny graph

### 68.3 Minimum Spanning Tree

Canonical trace:

```text
Find MST weight for edges AB:1, AC:4, BC:2, BD:5, CD:3.
<|S|>
<|0|> sort: AB1,BC2,CD3,AC4,BD5
<|1|> take AB
<|2|> take BC
<|3|> take CD
<|4|> vertices connected
<|5|> weight=1+2+3=6
<|/S|>
<|A|>
6
<|/A|>
```

Variants:
- edge skipped by cycle gate
- disconnected graph: no MST
- tied edge weights
- cut-property certificate

### 68.4 Matching and Assignment Tiny Cases

Canonical trace:

```text
Minimize assignment cost matrix [[4,1],[2,3]].
<|S|>
<|0|> perm (1,2): cost=4+3=7
<|1|> perm (2,1): cost=1+2=3
<|2|> min=3
<|3|> assign row1->col2,row2->col1
<|/S|>
<|A|>
3
<|/A|>
```

Variants:
- 3x3 enumeration with pruned ledger
- impossible perfect matching
- max weight matching
- tied optimal assignments

### 68.5 Integer Programming Tiny Cases

Canonical trace:

```text
Maximize $5x+3y$ with $2x+y<=4$, $x,y in {0,1}$.
<|S|>
<|0|> (0,0): feas, z=0
<|1|> (1,0): feas, z=5
<|2|> (0,1): feas, z=3
<|3|> (1,1): feas, z=8
<|4|> max=8 at (1,1)
<|/S|>
<|A|>
8 at (1,1)
<|/A|>
```

Variants:
- infeasible binary system
- LP relaxation gap: integer opt vs fractional opt
- knapsack capacity edge
- set-cover tiny enumeration

### 68.6 Combinatorial Optimization Assembly

Canonical trace:

```text
Choose projects A,B,C with values 6,5,4 and costs 4,3,2 under budget 5.
<|S|>
<|0|> feasible sets: {},A,B,C,BC
<|1|> v({})=0
<|2|> v(A)=6
<|3|> v(B)=5
<|4|> v(C)=4
<|5|> v(BC)=9
<|6|> max=9 at BC
<|/S|>
<|A|>
B,C
<|/A|>
```

Variants:
- bound plus construction
- greedy candidate rejected
- multiple optima
- graph constraint plus objective

## Stage 69: Numerical Optimization and ML Loss Geometry

### 69.1 Gradient Descent Updates

Canonical trace:

```text
One GD step for $f(x)=(x-4)^2$, $x_0=1$, eta=1/4.
<|S|>
<|0|> grad f=2(x-4)
<|1|> grad f(1)=-6
<|2|> x_1=x_0-eta grad
<|3|> x_1=1-(1/4)(-6)
<|4|> x_1=5/2
<|/S|>
<|A|>
5/2
<|/A|>
```

Variants:
- eta=0 no update
- too-large eta increases value
- exact convergence for eta=1/2 on `x^2`
- 2D diagonal quadratic

### 69.2 Newton Method Updates

Canonical trace:

```text
One Newton step for $f(x)=x^2-6x+10$, $x_0=0$.
<|S|>
<|0|> f'(x)=2x-6
<|1|> f''(x)=2
<|2|> x_1=x_0-f'(x_0)/f''(x_0)
<|3|> x_1=0-(-6)/2
<|4|> x_1=3
<|/S|>
<|A|>
3
<|/A|>
```

Variants:
- invalid if `f''(x0)=0`
- root-finding Newton form
- one-step quadratic optimum
- rational update

### 69.3 Conditioning and Curvature

Canonical trace:

```text
Find condition number for Hessian $H=diag(2,10)$.
<|S|>
<|0|> eig(H)={2,10}
<|1|> lambda_min=2
<|2|> lambda_max=10
<|3|> kappa=10/2=5
<|/S|>
<|A|>
5
<|/A|>
```

Variants:
- singular Hessian: `kappa=inf`
- non-PSD curvature gate
- 2x2 exact eigenvalues
- step bound `eta<2/L`

### 69.4 Least Squares Optimization

Canonical trace:

```text
Solve least squares for $A=[[1],[2]]$, $b=[3,5]$.
<|S|>
<|0|> A^T A=1^2+2^2=5
<|1|> A^T b=1*3+2*5=13
<|2|> (A^T A)x=A^T b
<|3|> 5x=13
<|4|> x=13/5
<|/S|>
<|A|>
13/5
<|/A|>
```

Variants:
- rank-deficient normal equation
- residual orthogonal: `A^T r=0`
- 2-variable system
- exact projection comparison

### 69.5 Logistic / Cross-Entropy Loss Atoms

Canonical trace:

```text
Compute one-hot cross entropy for class 2 with probs $(1/4,1/2,1/4)$.
<|S|>
<|0|> y=2
<|1|> p_y=1/2
<|2|> CE=-log(p_y)
<|3|> CE=-log(1/2)
<|4|> CE=log 2
<|/S|>
<|A|>
log 2
<|/A|>
```

Variants:
- invalid zero probability: `p_y=0 -> undefined`
- softmax normalization with small logits
- logistic gradient `sigma(w x)-y`
- multiclass gradient `p-y`

### 69.6 Regularization

Canonical trace:

```text
Minimize $(x-6)^2+2x^2$.
<|S|>
<|0|> f'(x)=2(x-6)+4x
<|1|> f'(x)=6x-12
<|2|> 6x-12=0
<|3|> x=2
<|4|> f(2)=16+8=24
<|/S|>
<|A|>
24 at x=2
<|/A|>
```

Variants:
- ridge closed form
- L1 soft threshold for 1D
- penalty comparison between two candidates
- lambda=0 recovers unregularized optimum

### 69.7 ML Optimization Assembly

Canonical trace:

```text
One update for squared loss $(wx-y)^2$ with $x=2,y=5,w_0=1,eta=1/8$.
<|S|>
<|0|> pred=w x=2
<|1|> err=pred-y=-3
<|2|> grad=2 err x
<|3|> grad=2(-3)(2)=-12
<|4|> w_1=1-(1/8)(-12)
<|5|> w_1=5/2
<|/S|>
<|A|>
5/2
<|/A|>
```

Variants:
- value decrease check
- add L2 penalty
- mini-batch average gradient
- classification metric after update

## Stage 70: Dynamic / Sequential Optimization

### 70.1 Bellman Recurrence Basics

Canonical trace:

```text
Given terminal $V_1(A)=3,V_1(B)=5$, rewards from S: A gives 2, B gives 0. Find $V_0(S)$.
<|S|>
<|0|> Q(S,A)=2+V_1(A)=5
<|1|> Q(S,B)=0+V_1(B)=5
<|2|> V_0(S)=max(5,5)=5
<|3|> argmax={A,B}
<|/S|>
<|A|>
5
<|/A|>
```

Variants:
- minimization recurrence
- discount factor rational
- terminal zero values
- tied actions

### 70.2 Policy Evaluation Tiny MDPs

Canonical trace:

```text
Policy takes A from S. Reward is 2, next state T has value 5, gamma=1/2.
<|S|>
<|0|> pi(S)=A
<|1|> r=2
<|2|> V(T)=5
<|3|> V(S)=r+gamma V(T)
<|4|> V(S)=2+(1/2)5=9/2
<|/S|>
<|A|>
9/2
<|/A|>
```

Variants:
- two next states with rational probabilities
- finite horizon rollout
- absorbing state
- zero reward path

### 70.3 Policy Improvement

Canonical trace:

```text
At state S, $Q(S,A)=7/2$ and $Q(S,B)=4$. Improve policy.
<|S|>
<|0|> Q_A=7/2
<|1|> Q_B=4
<|2|> 4>7/2
<|3|> pi_new(S)=B
<|/S|>
<|A|>
B
<|/A|>
```

Variants:
- tied Q-values: both valid
- dominated action
- epsilon-greedy gate if explicitly asked
- improvement rejected when current action already max

### 70.4 Dynamic Programming Optimization

Canonical trace:

```text
Knapsack capacity 5, items A:(w=2,v=3), B:(w=3,v=4).
<|S|>
<|0|> dp0(c)=0
<|1|> after A: dp(2..5)=3
<|2|> B alone at c=3 gives 4
<|3|> A+B at c=5 gives 7
<|4|> dp(5)=7
<|/S|>
<|A|>
7
<|/A|>
```

Variants:
- grid path min cost
- edit distance tiny table
- obstacle boundary
- zero capacity

### 70.5 Minimax Optimization

Canonical trace:

```text
Root MAX has children MIN nodes: L has leaves 3,5; R has leaves 2,8.
<|S|>
<|0|> V(L)=min(3,5)=3
<|1|> V(R)=min(2,8)=2
<|2|> V(root)=max(3,2)=3
<|3|> choose L
<|/S|>
<|A|>
3, choose L
<|/A|>
```

Variants:
- root MIN
- tied branches
- alpha/beta bound atom
- depth-3 tiny tree

### 70.6 Sequential Optimization Assembly

Canonical trace:

```text
State S: action A gives reward 1 then T with V=6; action B gives reward 4 then U with V=2. gamma=1/2.
<|S|>
<|0|> Q(S,A)=1+(1/2)6=4
<|1|> Q(S,B)=4+(1/2)2=5
<|2|> V(S)=max(4,5)=5
<|3|> argmax=B
<|/S|>
<|A|>
5, B
<|/A|>
```

Variants:
- probabilistic transition expected value
- policy evaluation then improvement
- DP recurrence plus action extraction
- terminal/absorbing state gate

## Implementation Notes

Recommended first build slice:

1. Stage 65
2. Stage 66
3. Stage 67

Then test whether traces remain learnable before adding algorithmic/discrete/sequential optimization. Stages 68-70 introduce more table/state notation and should reuse the earlier objective/candidate/gate grammar instead of inventing new trace prose.

Validator priority:

1. exact rational arithmetic
2. SymPy derivatives/Hessians for continuous cases
3. brute force enumeration for finite/discrete cases
4. Z3 for LP/IP feasibility gates
5. no floating-only ground truth
