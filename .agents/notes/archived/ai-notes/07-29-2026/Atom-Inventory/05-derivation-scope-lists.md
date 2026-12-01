# Derivation Scope — Flat Coverage Lists (2026-07-29)

**Purpose.** Define what the derivation space must eventually contain, so the
word-problem phase has a manifold to land on. Per the maintainer: LLMs will construct the word
problems and their traces, with a harness constraining answers by checking individual
atomics. **These lists are what that harness must be able to check.** Anything outside
the closure is smearing by construction.

Flat lists on purpose. No status, no tiering, no evidence — this is the target, not a
measurement. Coverage against it is a later pass.

Ordering constraints that apply to everything below:
- **Derive-then-apply.** The trace derives the general form, then applies it to drawn
  values; the answer is the applied result so it varies with the instance. Deriving to
  a fixed named formula puts 10-15x weight on a memorizable constant.
- **One canonical derivation per result**, declared. Two valid paths = non-unique
  target = unlearnable.
- Token budget is relaxed for this stage (larger seq, smaller batch). The model's
  attention is linear, so long derivations are affordable.

---

## 1. DERIVATIONS — results that must be derived, not merely applied

### 1.1 Algebra
- quadratic formula from completing the square
- vertex form and axis of symmetry
- discriminant and root-nature classification
- Vieta's formulas from the factored form
- sum of an arithmetic series (Gauss pairing)
- sum of a finite geometric series (multiply-and-subtract)
- infinite geometric series as a limit
- binomial theorem from the Pascal recursion
- difference of squares / sum and difference of cubes
- factor theorem and remainder theorem
- polynomial long division and synthetic division equivalence
- rational root theorem
- exponent laws from repeated multiplication
- logarithm laws from exponent laws
- change-of-base formula
- compound interest from repeated multiplication
- continuous compounding as the limit of (1+r/n)^n
- amortization / annuity formula from a geometric sum
- arithmetic-geometric mean inequality from (√a−√b)² ≥ 0
- Cauchy-Schwarz from the discriminant of a quadratic in t
- triangle inequality

### 1.2 Geometry
- distance formula from the Pythagorean theorem
- midpoint and section formulas
- slope; point-slope, slope-intercept, standard form equivalences
- circle equation from the distance formula
- parabola, ellipse, hyperbola from focus-directrix
- Pythagorean theorem (at least two canonical derivations, one chosen)
- law of cosines from Pythagoras plus projection
- law of sines from the area formula
- circumradius relation a/sin A = 2R
- inradius r = Area/s
- area = ½ab·sin C
- Heron's formula from the law of cosines
- shoelace formula
- Ptolemy from similar triangles
- Stewart's theorem
- angle-bisector length and ratio
- median length; centroid 2:1 ratio
- Euler line relation
- nine-point circle radius
- power of a point from similar triangles
- inscribed-angle theorem from the central angle
- area of a circle by limit or sector decomposition
- circumference from the definition of π
- arc length and sector area in radians
- volume of a cone, sphere, pyramid (Cavalieri or integration)
- surface area of a sphere and a cone
- Euler's polyhedron formula V − E + F = 2

### 1.3 Trigonometry
- Pythagorean identities from the unit circle
- cofunction identities
- sum and difference identities (rotation or Euler)
- double-angle from the sum identity
- half-angle from double-angle
- triple-angle
- power-reduction
- product-to-sum and sum-to-product
- tangent addition
- Weierstrass (half-angle tangent) substitution
- exact values at special angles from 30-60-90 and 45-45-90
- De Moivre from Euler's formula
- multiple-angle identities from De Moivre
- roots of unity and their sum
- arctan addition formula

### 1.4 Calculus and analysis
- derivative of x^n from first principles
- derivative of sin, cos, exp, ln from limits
- product rule from first principles
- quotient rule from the product rule
- chain rule from first principles
- implicit differentiation from the chain rule
- logarithmic differentiation
- inverse-function derivative
- Rolle's theorem, then the mean value theorem from it
- first- and second-derivative tests from the MVT
- L'Hôpital from Cauchy's MVT
- Riemann sum to definite integral
- FTC part I and part II
- integration by parts from the product rule
- u-substitution from the chain rule
- partial fractions from a common-denominator identity
- trigonometric substitution
- arc length from Pythagoras plus a limit
- volume of revolution — disk and shell
- surface of revolution
- centroid and center of mass
- Taylor series from repeated differentiation
- Lagrange remainder bound
- Euler's formula from the series
- ratio, root, integral, comparison, alternating tests
- geometric-series radius of convergence
- sequence limit from an explicit-N witness
- squeeze theorem
- IVT and EVT statements and their use conditions

### 1.5 Linear algebra
- 2×2 inverse from the adjugate
- determinant as signed area / volume
- determinant multiplicativity
- cofactor expansion from permutation definition
- Cramer's rule from determinants
- rank-nullity
- characteristic polynomial to eigenvalues
- diagonalization; matrix powers via PDⁿP⁻¹
- Cayley-Hamilton (2×2 at minimum)
- projection formula from orthogonality
- Gram-Schmidt from repeated projection
- normal equations from minimizing squared error
- 2×2 exact SVD
- trace and determinant as symmetric functions of eigenvalues
- change-of-basis matrix
- rotation and reflection matrices from trigonometry
- linear recurrence closed form by matrix powers

### 1.6 Probability and statistics
- combinations from permutations by overcounting
- stars and bars by bijection
- inclusion-exclusion from complementary counting
- derangement formula from inclusion-exclusion
- binomial pmf from counting
- geometric and negative-binomial pmf
- hypergeometric pmf
- Poisson as a binomial limit
- expectation definition; linearity of expectation
- Var(X) = E[X²] − E[X]²
- variance of a sum under independence
- covariance and the correlation coefficient from standardization
- Bayes' theorem from the conditional-probability definition
- law of total probability
- Markov inequality, then Chebyshev from it
- weak law of large numbers from Chebyshev
- standard error of the mean
- least-squares regression coefficients
- R² from variance decomposition
- confidence interval construction
- z-score and standardization
- entropy, cross-entropy, KL divergence
- maximum-likelihood estimator for simple families

### 1.7 Number theory and discrete
- Euclidean algorithm and its correctness
- Bezout from the extended Euclidean algorithm
- CRT construction (not just the solve)
- Fermat's little theorem
- Euler's theorem and the totient formula
- divisor-count and divisor-sum formulas from factorization
- geometric-series form of the divisor sum
- Wilson's theorem
- Legendre's factorial-valuation formula
- handshake lemma
- Catalan numbers by recursion and by reflection
- Stirling and Bell recursions
- Burnside's lemma
- master theorem
- recurrence solution by characteristic equation
- generating function to closed form
- pigeonhole bound

### 1.8 Physics and applied — these DO derive
- v = v₀ + at by integrating constant acceleration
- s = v₀t + ½at² by integrating velocity
- v² = v₀² + 2as by eliminating t
- projectile range, max height, time of flight
- work-energy theorem by integrating F = ma
- kinetic and gravitational potential energy
- momentum and impulse
- centripetal acceleration
- series and parallel resistance
- RC and RL time constants from the governing ODE
- exponential decay from dN/dt = −λN
- half-life from the decay law
- logistic growth from its ODE
- terminal velocity from force balance
- simple harmonic motion from Hooke's law
- Doppler shift
- ideal-gas relations between state variables

*Definitional laws (F = ma, Coulomb, Ohm) are stated, not derived — that is a small
subset, and the earlier claim that "physics mostly doesn't derive" was wrong.*

### 1.9 Applied rates, mixtures, growth — the word-problem workhorses
All absent from the corpus today (see §3b.4). Every one of these derives.
- distance-rate-time relations and their rearrangements
- combined work rate 1/T = 1/t₁ + 1/t₂ from additive rates
- mixture / concentration balance c₁v₁ + c₂v₂ = c_f v_f from conservation of solute
- percent change, successive percent change, percent error
- unit conversion as multiplication by 1 (dimensional-factor chains)
- ratio and proportion; direct, inverse and joint variation
- scaling laws (area ∝ L², volume ∝ L³)
- weighted average / weighted mean
- exponential growth N = N₀e^{kt} from dN/dt = kN
- exponential decay and half-life t½ = ln2/λ
- doubling time from a growth rate
- Newton's law of cooling from its ODE
- logistic growth from its ODE
- simple interest from repeated addition
- compound interest from repeated multiplication
- continuous compounding as a limit
- annuity / amortization from a geometric sum
- gravitation F = Gm₁m₂/r² (stated) and orbital relations (derived)
- ideal gas relations between state variables
- v = fλ from the definition of period
- Snell's law application and total internal reflection condition
- thin-lens equation and magnification

---

## 2. ANALYTICAL METHODS AND PROCESSES — canonical multi-step procedures

Reusable machinery. Each is one `route:` with a fixed internal shape.

- completing the square
- partial-fraction decomposition
- polynomial long division / synthetic division
- rational-root search
- substitution to reduce degree
- general change of variables
- separation of variables (ODE)
- integrating factor
- method of undetermined coefficients
- characteristic equation (ODE and linear recurrence)
- generating-function coefficient extraction
- diagonalization for matrix powers
- eigendecomposition
- analytical PCA on small rational matrices (covariance → characteristic polynomial →
  exact eigenvalues → eigenvectors → projection → variance explained)
- least squares via normal equations
- Gram-Schmidt orthogonalization
- Gaussian elimination and RREF
- Cramer's rule
- Lagrange multipliers
- KKT conditions
- linear-programming vertex enumeration and duality bound
- symbolic Newton step
- fixed-point iteration
- bisection invariant
- Lagrange and Newton interpolation
- Taylor approximation with an error bound
- asymptotic / big-O analysis
- recurrence solving (iteration, characteristic, master theorem)
- dimensional analysis and Buckingham Pi
- unit-conversion chains
- order-of-magnitude and Fermi estimation
- related-rates setup
- optimization setup (objective, constraint, domain, boundary vs interior)
- Riemann-sum-to-integral setup
- disk and shell method setup
- centroid and center-of-mass setup
- first-step analysis for expected value
- Markov-chain steady state
- Bayesian update
- hypothesis-test procedure
- regression with residual analysis
- invariant and monovariant construction
- extremal principle
- pigeonhole application
- double counting
- bijection construction
- casework partition with exhaustiveness check
- symmetry exploitation
- normalization and homogenization
- Ravi, trigonometric and Weierstrass substitutions
- coordinate placement (choice of origin and axes)
- complex-number placement for geometry
- vector methods
- barycentric coordinates
- inversion
- homothety and spiral similarity
- WLOG with justification
- strengthening the induction hypothesis

---

## 3. TRANSLATION AND MODELLING — the word-problem layer

**This is the bridge's grammar**, and it is where the LLM-constructed word problems
must land. Currently near-absent: band 79 exists for dimensional reasoning but is 100%
symbolic-given with zero word-problem framing, and no stage in the main schedule takes
an un-symbolized question.

- identify the quantities present
- assign variables to quantities
- extract given values with their units
- identify the asked quantity
- recognize the relationship type (rate, ratio, part-whole, comparison, rate-of-change,
  accumulation, constraint)
- state the governing relation
- set up the equation or system
- check dimensional consistency of the setup
- check the domain (non-negative length, integer count, probability in [0,1])
- convert units
- select the method (**RL's job, not pretraining's — listed here for the harness, not
  as a stage**)
- execute the derivation or computation
- interpret the numeric result back into the problem's terms
- sanity-check the magnitude
- state assumptions made
- identify insufficient or contradictory data
- identify extraneous given data

---

## 3b. FORMULA GROUNDING — conventional notation as a companion mode

**Maintainer ruling, 2026-07-29:** the randomized-symbol bank was correct for its purpose —
"we used them there as good anchors for generalizing algebra." Randomization teaches
rearrangement *mechanics* generalized over arbitrary letters, and 5.8.x does that
honestly (`sym_engine.solve_for` walks the tree, one inverse op per line, no
templating). **This adds a companion mode; it does not replace it.** Randomization
stays dominant.

The ordering was right and matches the manifold-before-NL argument: general structure
first, grounded instances second. Grounding has nowhere to attach until the mechanics
generalize.

Measured problem: **0 of 3,000 draws preserve conventional variable names.** Ohm's law
ships as `β = fH`, F=ma as `H = υν`. The bank is a library of equation *shapes*, not
formula *knowledge*, and `alg.lit.formula_substitution` is marked `covered` in the atom
inventory by the three stages that erase the formula.

**Why this is a prerequisite for §3, not a nice-to-have.** The translation layer maps
prose to symbolic setup. If the model has never seen `F = ma` with those letters, a
word problem saying "force equals mass times acceleration" binds to nothing — the
encoder has no target. Symbol grounding is what makes the manifold *addressable from
language*; derivation is what makes it compositional. Neither substitutes for the
other, and grounding is far cheaper: the mechanism exists, it needs a caller that
declines randomization.

### 3b.1 Where context lives without polluting the trace

Traces carry no English. Context enters through two already-legal channels:

- **The question carries the natural language** — input-distribution problem, already
  heavily spun.
- **The trace carries conventional symbols and units** — `F`, `m`, `a`, `N`, `kg`,
  `m/s²` are mathematical notation, not English abbreviations. Same test that makes
  `\gcd` signal and bare `gcd` noise.

```
question:  A 12 kg object accelerates at 3 m/s². Find the net force.
given: m=12 kg, a=3 m/s²
goal:  F
use:   F=ma
eval:  F=12·3=36
answer: F=36 N
```

Binds *mass*/*acceleration*/*force* → `m`/`a`/`F`, establishes `F=ma` in conventional
symbols, propagates units, zero English in the trace.

### 3b.2 The legality gate

**The (givens, target) pair must uniquely determine the formula.** Given `m` and `a`,
asking `F`, there is one path — determined, not selected. The moment a given-set admits
two formulas the model is being asked to *choose*, and choice is RL's.

Build as a **gate, not a guideline**: model the bank as a graph and reject any instance
whose (givens, target) pair has more than one path. This is the constraint that erodes
silently otherwise.

Free bonus: **units give partial verification.** A dimensional-consistency line is a
genuine independent recomputation of the answer's *type* (not its value). Costs one
line, partially satisfies §7.1 A7.

### 3b.3 Prerequisite — unify the banks first

Cannot be built on the current structure:
- **Two disjoint banks**, 89 formulas total: `formula_bank.py` (55 — not 110, and not
  the "~79" its own docstring claims) and a second inline bank of 34 dicts inside
  `formula_substitution.py`, which **never imports** `FORMULA_BANK`.
- **No shared schema**, no unit metadata anywhere.
- **13 deleted IDs** (G10, V8, K4, F8, E5, TR1/2/3, M1/3/4/5…). Trigonometry is one
  formula because TR1-3 were removed — a seventh restructure-drops-content instance.

First task is small: merge the banks, add `units` and `conventional_symbols` fields,
restore or retire the holes deliberately.

### 3b.4 The grounded subset

Not all 89. Value concentrates in formulas a word problem actually invokes and whose
notation is universally conventional. **✚ = absent from both banks today.**

**Rates, proportion, mixtures — the most common word-problem family of all**
- d = rt
- combined work rate 1/T = 1/t₁ + 1/t₂ ✚
- mixture/concentration c₁v₁ + c₂v₂ = c_f v_f ✚
- percent change ✚
- unit-conversion factors ✚
- ratio and proportion ✚
- density ρ = m/V

**Mechanics**
- F = ma
- v = v₀ + at
- s = v₀t + ½at²
- v² = v₀² + 2as
- p = mv
- KE = ½mv²
- PE = mgh
- W = Fd
- P = W/t
- F = kx (Hooke)
- a_c = v²/r
- F = Gm₁m₂/r² ✚

**Electricity and thermal**
- V = IR
- P = IV
- series and parallel resistance
- Q = It
- C = Q/V
- Q = mcΔT
- PV = nRT ✚

**Growth and decay — entirely absent, and high word-problem frequency**
- exponential growth N = N₀e^{kt} ✚
- exponential decay N = N₀e^{−λt} ✚
- half-life t½ = ln2/λ ✚
- Newton's law of cooling ✚
- logistic growth ✚

**Finance — mostly absent**
- simple interest I = Prt
- compound interest A = P(1+r/n)^{nt} ✚
- continuous compounding A = Pe^{rt} ✚
- annuity / amortization ✚

**Geometry — conventional and already present**
- A = πr², C = 2πr
- A = ½bh; A = bh; A = ½(b₁+b₂)h
- V = lwh; V = πr²h; V = ⅓πr²h; V = 4⁄3πr³
- SA = 4πr²
- a² + b² = c²
- Heron A = √(s(s−a)(s−b)(s−c))

**Statistics**
- mean, variance, standard deviation
- z = (x−μ)/σ
- standard error σ/√n ✚
- correlation coefficient r ✚
- least-squares regression line

**Waves and optics — tier 2, ground only if cheap**
- v = fλ ✚
- Snell n₁sin θ₁ = n₂sin θ₂ ✚
- thin lens 1/f = 1/d_o + 1/d_i ✚

Note how many carry ✚. The grounding work is **majority new-formula work**, not
relabelling — and the exponential/log applied family is the single largest hole, since
bands 6.9/6.10 teach exponent and logarithm algebra and nothing in the corpus applies
it.

### 3b.5 Stays randomize-only

- obscure volume and surface-area variants
- formulas with no universal symbol convention
- anything whose value is purely as an algebraic *shape* for rearrangement drilling

These are doing their job. Leave them.

### 3b.6 Also unjoined

Band 79 does genuine dimensional reasoning and has **zero connection to either bank**.
The corpus owns a dimensional reasoner and a formula library and never joins them.
Joining them is what makes §3b.2's unit line and the whole applied-word-problem family
work.

## 3c. NUMBER-SPACE COVERAGE — a dimension nothing has audited

**The maintainer, 2026-07-29:** "a lot of later stages stay to 2 digit whole numbers or
fractions. We have a lot of opportunity to add in different number spaces here. Not
everything needs to be a real number."

**RE-MEASURED 2026-07-29 with full generator coverage** (see §3d — bands 12-84 are
1:1, so this is lane-complete; bands 1-11 include every diversity lane). Numerals
extracted from the **answer**, which is where the 10-15x token weight lands.
797 stages x 8 draws for 12-84, 371 (stage, generator) pairs x 12 draws for 1-11.

| magnitude | bands 12-84 | bands 1-11 |
|---|---:|---:|
| exactly zero | 7.0% | 3.9% |
| **strictly between 0 and 1** *(numerals — see §3c.4, this row is an artifact)* | 0.0% | 0.4% |
| single digit | **61.9%** | 44.4% |
| 10-99 | 23.6% | 26.5% |
| 100-999 | 6.7% | **23.9%** |
| 1e3-1e6 | 0.7% | 1.0% |
| **>1e6** | **0.0%** | 0.0% |

| kind (draws containing ≥1) | bands 12-84 | bands 1-11 |
|---|---:|---:|
| integer | 4807 | 3488 |
| fraction | 693 | 622 |
| **decimal** | **5** | 358 |
| **radical** | **19** | 189 |
| transcendental | 66 | 72 |
| complex | 44 | 7 |

**The headline is not "the curriculum uses small numbers" — it is that the later
half NARROWED.** Bands 12-84 put 92.5% of answer numerals below 100 (counting
zero) and have essentially abandoned decimals (5 draws) and radicals (19), while
the foundations bands are three to four times richer on exactly those axes
(23.9% in the hundreds, 358 decimals, 189 radicals). Nothing above 1e6 anywhere in 12-84. *(The (0,1) row measures numerals, not
values, and undercounts badly — §3c.4 re-measures it as 4.7% of parseable answers,
all of them fractions.)*

That direction is backwards for the plan: the hardest, most transferable material
sits in the bands with the thinnest number space, and it is the bands the NL
word-problem phase will lean on hardest.

*(Supersedes the first-generator figures of earlier the same day — 56.0/27.4/7.7/
3.3/0.5. Those were within a few points, which is itself the evidence that
first-generator sampling was not the distortion §3d feared.)*

### Why this is load-bearing, not cosmetic

1. **Action space.** A numeric representation trained almost entirely on single-digit
   integers is not known to extend. This is the same argument as commutative coverage
   — the untrained region is literally out-of-distribution.
2. **The manifold.** Word problems carry real-world magnitudes: populations, currency,
   measurements, tolerances. A manifold built on 1-digit integers does not cover where
   the NL phase will land.
3. **It was partly FORCED, and the forcing is being removed.** The standing ceiling
   rule is "shrink the instance, not the derivation" — large numbers eat the 512-token
   budget. With linear attention and a relaxed budget for the derivation post-stage,
   that constraint lifts. **This is the right moment to widen number space**, and it
   would have been the wrong moment before.

### 3c.1 Magnitude and format ranges to cover
- single digit
- 2-3 digit
- 4-6 digit
- large (>1e6), including comma-grouped rendering
- strictly sub-unit values in (0,1) — 4.7% of parseable answers in 12-84 and
  **0 of them decimal** (§3c.4); decimals are the gap, not the values
- mixed-scale instances (very large combined with very small)
- scientific and engineering notation
- negatives across every range above
- terminating decimals, repeating decimals, deliberately rounded values
- exact-vs-approximate pairs (√2 alongside 1.414…)

### 3c.2 Number systems to cover — "not everything needs to be a real number"
- ℕ and ℤ
- ℚ: proper, improper, mixed, reduced and unreduced forms
- exact surds and algebraic irrationals (√2, ∛5, nested radicals, golden ratio)
- transcendental symbols (π, e) and their combinations
- ℝ as decimals with declared precision
- ℂ in rectangular form
- ℂ in polar / exponential form
- Gaussian integers ℤ[i]
- Eisenstein integers
- modular ℤ/nℤ
- finite fields F_p and F_{p^k}
- p-adic valuation and p-adic distance
- polynomial rings F[x] and their quotients
- matrices as ring elements
- vectors and tuples as answer values
- sets and multisets as answer values
- intervals and interval arithmetic
- quaternions
- dual numbers (the autodiff connection)
- tropical / min-plus semiring
- Boolean algebra as a ring
- continued-fraction representation
- unit-bearing quantities (ties to §3b)

The symbolic engine already handles exact radicals, π/e, and rational arithmetic
natively, so the algebraic-irrational and transcendental rows just became cheap.

### 3c.3 HOW TO APPLY IT — The maintainer's ruling, 2026-07-29

> *"We don't need to cover every space for every single stage and type of data. We
> just need to pepper in the variety to keep the model generalizing. The 0 to 1
> normalization is critical though. The models closest to max token count can just
> be skipped for this variety."*

**This supersedes the coverage-matrix reading of §3c.1/§3c.2 above.** Those two lists
stay as the *vocabulary* of number spaces; they are **not** a per-stage checklist and
must not be turned into 443 atoms × 12 systems of substages. Three consequences:

**1. Peppering, not coverage. A low injection rate across many stages.**
No new substages, no copy-then-extend churn, no schedule changes — each eligible
stage occasionally draws from a wider space instead of always drawing small
integers. Cheaper than dedicated substages and it preserves every stage's existing
trace shape and SNR profile.

**2. Peppering is contract-safe BY CONSTRUCTION, but only for one reason — state it
so nobody breaks it.** A varied number changes the *question text*, so
`Simplify 0.25 + 1/2` and `Simplify 3 + 5` are different questions and each still
has exactly one trace shape. That is why peppering is legal where a hidden
difficulty knob would not be.

> **The rule this implies: the number's KIND must be visible in the question, never
> drawn independently of it.** A generator that draws "represent the result as a
> decimal or as a fraction" without disclosing which is the ungrounded-operator
> defect (27.4) in a new costume — same-question → different-trace-shape, which is
> unlearnable. Peppering the *instance* is fine; peppering the *representation of
> the answer* is not.

**3. The token ceiling stops being a blocker and becomes an eligibility filter.**
Measured 2026-07-29 with the real StarCoder2 tokenizer over 1,108 stages, reserving
**80 tokens** for wider numerals plus a notation contract (p95 ≤ 432):

| | stages | share |
|---|---:|---:|
| **ELIGIBLE** for number variety | **995** | 89.8% |
| **SKIP** — too close to the ceiling | **113** | 10.2% |

The eligible set has real room: median p95 among them is 234 tokens, leaving ~278
spare. **The skip list (113 stages):**

```
3.13, 3.15.3.3, 4.10.2, 4.10.5, 4.11.3, 6.22.3, 6.22.5, 16.11, 19.7, 19.12,
19.18, 21.7, 21.8, 23.1, 24.6, 24.14, 25.1, 25.2, 25.3, 25.8, 25.9, 25.15,
26.5, 26.12, 26.13, 27.15, 28.8, 28.10, 28.15, 30.2, 30.4, 30.6, 30.7, 30.8,
30.9, 30.11, 30.12, 32.8, 33.6, 34.13, 34.14, 34.16, 34.17, 34.18, 34.20,
37.5, 37.7, 58.5, 59.5, 60.2, 60.2.3, 60.5, 61.1, 61.6, 61.7, 62.2, 62.2.1,
62.2.3, 62.2.4, 62.3, 62.4, 62.7, 64.4, 68.1, 69.7, 71.1, 71.2, 72.1, 72.6,
72.9, 72.10, 73.1, 73.2, 73.4, 73.5, 73.7, 73.8, 74.1, 74.4, 74.5, 74.6,
74.7, 74.9, 74.10, 75.2, 75.6, 75.8, 76.4, 76.6, 76.8, 77.3, 77.5, 77.6,
77.7, 77.8, 78.2, 78.3, 78.4, 78.6, 78.8, 78.9, 79.8, 80.6, 80.8, 82.8,
83.1, 83.2, 83.7, 83.8, 84.3, 84.4, 84.9, 84.10
```

Densest in bands 30 (8/12), 73 (6/8), 74 (7/10), 62 (7/11), 77 (5/8), 78 (6/9),
25 (6/15), 34 (6/21). **Skipping is not the same as ignoring** — 13 of these are
D-9, already losing their answer block, and stay a repair item independent of
number space.

### 3c.4 The (0,1) band — the answer is a DECIMAL, and the metric above was wrong

> **The maintainer, 2026-07-29:** *"For our 0 to 1 needs I think we should give a decimal
> answer. We have a lot of small fractions in other places, I think here we are
> looking for decimal."*

**He is right, and the "0.0% strictly between 0 and 1" figure everywhere above this
line is a measurement artifact — correct it.** That scan extracted *numerals* from
the answer string, so a stage answering `3/4` contributed two numerals to the 1-9
bucket and nothing to (0,1). It could not see the small fractions.

Re-measured by parsing the answer to a `Fraction` and testing the **value**:

| | bands 1-11 | bands 12-84 |
|---|---:|---:|
| scalar-parseable answers | 1004 | 2538 |
| **answer value strictly in (0,1)** | **138 (13.7%)** | **119 (4.7%)** |
| …represented as a fraction | 125 | **119** |
| …represented as a decimal | 13 | **0** |

Stages producing any (0,1) answer: **69 of 1108 (6.2%)** — concentrated in 3.x
(fraction arithmetic), 31.x, 36.12, 44.1.

**So the gap is not values in (0,1). It is the DECIMAL REPRESENTATION of them:
0 of 119 in bands 12-84.** The fractions are already carried elsewhere, exactly as
The maintainer said. Target decimals here and the two representations become complementary
instead of redundant.

#### Terminating vs non-terminating — the decision the decimal ruling forces

A decimal answer cannot represent `1/3` exactly, so each (0,1) draw needs one of:

- **(a) Terminating only** — restrict denominators to `2^a·5^b`
  (2, 4, 5, 8, 10, 16, 20, 25, 32, 40, 50, 64, 80, 100, 125, …). Exact, no rounding,
  no notation debt, and it still yields plenty of spread: 0.5, 0.25, 0.75, 0.125,
  0.375, 0.2, 0.4, 0.6, 0.8, 0.05, 0.16, 0.0625, 0.024 … **Recommended default.**
- **(b) Declared-precision rounding** — required where the mathematics forces
  non-termination (a 1/3 probability, a correlation coefficient, a convergence
  rate). **The question MUST state the precision.** An undisclosed rounding choice
  is the 27.4 ungrounded-operator defect again: same question, two valid answers.

The machinery for (b) already exists — `generators/rounded_closure.py` and
`rounded_closure_bandc.py`, 36 in-tree references to "decimal places" — but only
**4 stages** currently declare a precision in the question (6.22.2, 15.8, 37.11,
77.1). So the pattern is proven and almost unused; it is available rather than new
work.

#### The grader is still a prerequisite, and the ruling sharpens why

Choosing decimal narrows the grader fix but does **not** remove it, and the reason
is the coexistence itself: after this lands, bands 12-84 carry 119 fraction-valued
(0,1) answers *and* new decimal-valued ones. A model trained on both **will
cross-emit** — `0.75` where the target is `3/4`, `1/2` where the target is `0.5`.
That makes the rational fold better justified than it was, not less.

Minimum viable, cheapest first:
1. **String-level (trivial, needed even in an all-decimal world):** trailing zeros
   `0.50`≡`0.5`, leading dot `.5`≡`0.5`, integer/float `1`≡`1.0`.
2. **Exact-rational comparison (the real fix):** parse both sides to `Fraction`
   when both are numeric, compare, keep the string path as fallback. This is what
   folds `0.25`≡`1/4` and `2/4`≡`1/2`.
3. **Percent** `25%`≡`0.25` only if a stage actually emits percent — do not add
   speculatively.

The measured state of the grader today, and why this is not optional:

**`training/grading.py::normalize_answer` folds 1 of 15 equivalent
(0,1) representations.** Measured 2026-07-29:

| a | b | folds? |
|---|---|---|
| `0.25` | `1/4` | **NO** |
| `0.5` | `1/2` | **NO** |
| `.5` | `0.5` | **NO** |
| `0.50` | `0.5` | **NO** |
| `2/4` | `1/2` | **NO** |
| `25%` | `0.25` | **NO** |
| `1` | `1.0` | **NO** |
| `0.125` | `1/8` | **NO** |
| `\frac{1}{4}` | `1/4` | YES |

It is a *string* normalizer — it strips LaTeX, braces, commas and folds dash
glyphs, and that is all. It has no numeric comparison, so it cannot fold decimal ↔
fraction, unreduced fractions, trailing zeros, leading-dot, integer ↔ float, or
percent ↔ decimal.

**This is the U+2212 bug's exact shape, waiting to happen at ~15x the scale.**
That bug cost 46 stages their `gen_em` because traces taught one minus glyph and
the grader compared against another. Add (0,1) values to the corpus and the first
thing that happens is a model emitting `1/2` where the generator stored `0.5`, or
`0.5` where it stored `1/2`, scoring **zero while being exactly right**. Unlike
U+2212 this is not a one-line character fold — it needs an exact-rational
comparison path.

**This does not contradict the ruling that answer formats stay unnormalised in the
data.** Data varies deliberately; the comparator tolerates. That is precisely the
division `fold_dashes` established.

**Order of work for (0,1), and the first item is not optional:**
1. **Grader**: add exact-rational equivalence to `normalize_answer` (parse both
   sides to `Fraction` when both are numeric and compare; keep the string path as
   fallback). Grader-only change — moves no training data, so it is frontier-safe.
2. **Notation**: (0,1) needs its hidden state exposed like every other kind — the
   integer shift/restore contract already exists at stages 2/4 and is the model to
   copy. A bare `0.375` with no decomposition is a magic jump.
3. **Then** pepper the values in, over the 995 eligible stages.

**Why (0,1) is worth this and the other kinds are not:** it is not one more number
format. It is probability, ratio, proportion, correlation, error bound, convergence
rate, efficiency, percentage, unit interval, normalized vector — and the
*normalization operation itself* (divide by a total, by a norm, by a max), which is
everywhere in the mathematics a general assistant is actually asked about.
`probability_statistics_information` is simultaneously one of the weakest domains in
the inventory (68 atoms, 18 gaps, 7 partial). **Those are the same hole.**

## 3d. Multi-generator coverage — RESOLVED 2026-07-29, and the earlier claim was wrong

**The original entry here said "29 stages have more than two registered generators"
and implied the 12-84 scans were under-sampled. The count was right; the scope was
wrong.** Re-measured directly off the registry with
`scratchpad/full_coverage_scan.py`:

| band range | stages | (stage, generator) pairs | multi-generator stages |
|---|---:|---:|---:|
| **12-84** | 797 | **797** | **0** |
| 1-11 | 311 | 371 | 31 |

**Bands 12-84 are exactly 1:1.** Every stage there has precisely one registered
generator, so `for_stage(sid)[0]` was lane-complete after all and *no* 12-84 number
in this audit was diluted — not the 15 inventories, not the check-line
classification, not the gate-failure rate, not the number-space measurement.

The 29 stages with three generators are **all in band 6**: 6.2.x, 6.3.x, 6.9.x,
6.10.x, 6.11.x, 6.12.x. Each is a base generator plus two deliberate variety lanes
(`alg_foil_basic` + `poly_foil_diversity_a_6_2_1` + `…_b_6_2_1`). Two more stages
carry two generators, for 31 in 1-11.

**Those lanes are doing real work — they are not wrappers that wrap nothing.**
Measured at 12 draws each, the extra lanes widen the unique-answer set on
**31 of 31** stages, roughly doubling it (6.2.1: 11 → 26; 6.3.1: 12 → 27;
6.9.1: 12 → 26; 6.10.1: 6 → 11; 6.12.1: 10 → 17). Zero no-ops.

**Consequence.** The re-run the maintainer ordered is done and it *confirmed* the existing
numbers rather than overturning them. The one place first-generator sampling would
have mattered — band 6 — sits below the audit's 12-84 window and is behind the
frontier anyway. Close this item.

**Residual measurement limit, and it is a different one.** The harnesses read
`Problem.question_template`. That is correct for answers and numerals (they are
never spun) but **wrong for anything about the question surface** — the training
path spins first (`datasets/synthetic.py:396`, `shard_manager.py:417`). Every
question-side statistic in §3f below is computed on **spun** text for this reason.

## 3e. Rulings on other proposed gaps (the maintainer, 2026-07-29)

- **Difficulty parameter — DEPRECATED.** Everything runs at difficulty 1. Stages that
  still respond to it are vestigial, not a progression mechanism. Do not file this.
- **Question-side / input-distribution audit** — **DONE 2026-07-29, see §3f.** The
  named starting point (`language/banks/queries.py` position-unawareness) turned out
  to be already fixed; the real finding is elsewhere.
- **Eval drawn from training generators — INTENTIONAL.** Not contamination.
- **Probing the current model — out of scope, wrong framing.** The plan is: train the
  current model through all 84 stages, take notes on needed changes, then apply changes
  and re-run only the changed stages. The model is a fixed variable right now.
- **RL substrate audit — fine as is**, needs a finished model before it is useful.
- **Notation variation between stages is INTENTIONAL** — it is trace robustness, not
  drift. Likewise answer formats are deliberately unnormalised in the data. *(Distinct
  from the grader, which must still fold equivalents — that is what the U+2212
  `fold_dashes` fix did, and without it varied data reads as wrong answers.)*

## 3f. QUESTION SIDE — the input distribution the NL bridge has to encode from

All figures below are computed on **spun** text, using the same `PHRASE_BANKS`
object the training path constructs (`datasets/synthetic.py:396`,
`rl/source.py:232`). Harnesses: `scratchpad/full_coverage_scan.py`,
`scratchpad/slot_survival_scan.py`, `scratchpad/question_frame_scan.py`.

### 3f.1 The headline: bands 12-84 do not ask questions, they emit records

| | bands 1-11 | bands 12-84 |
|---|---:|---:|
| explicit `Data:` / `Setup:` / `Inputs:` / `Given:` marker | **0.0%** | **26.0%** |
| ≥2 `key=value` pairs in the question | 5.5% | **46.8%** |
| median question length (words) | 7 | 13 |
| top leading words | find, what, solve, determine, evaluate | compute, **use**, **for**, **work**, **task** |

n = 2,226 and 4,782 spun questions respectively.

Nearly half of every question in the upper two-thirds of the curriculum is
**prose frame + machine-readable parameter blob**:

```
Task (infinite Descent Atoms): Run the Euclidean descent to termination;
report the terminal first entry. Inputs: start=(52,51), map=(a,b)→(b, a mod b)

Use exact finite checks on the count data x_(n+1)=(2)x_n+(0), x0=0, A=0, B=0, n=4
to close induction on recurrences.

Recompute the checked affine-value leaf, completing Algebra Proof Leaf.
Data: f(x)=99x+10; target=109
```

**Why this matters more than it looks.** This is not a defect against the
pretraining contract — the blob makes the trace shape maximally determined,
which is exactly what the contract demands, and per §3e naming the technique is
correct. It is a problem for **the phase after this one**. The manifold argument
says the NL stage learns an *encoder* from high-entropy prose into the
low-entropy derivation space. But the model's prior for "what a math question
looks like" is being set, in the bands carrying the hardest math, to a format no
word problem ever takes. The encoder has to be learned against a prior that
actively contradicts its input domain.

Two things follow for the build:
1. **The derivation post-stage should not inherit the blob format.** It sits
   between here and NL; it is the natural place to start moving the question
   surface toward prose while the trace stays canonical.
2. **The blob is a good thing to keep as a *second* lane, not the only lane.**
   A question that appears in both forms — prose and record — over the same
   instance teaches the model they denote the same thing. That is cheap and it
   is the same argument as commutative coverage.

### 3f.2 Question-frame diversity — broadly healthy, with one bad band

Frame = the spun question with every numeral, math span, bracketed list and
`key=value` collapsed to `#`. 1,108 stages, 24 draws per generator.

- Median stage produces **8-10** distinct frames. Bands 71-84 sit at **~23**, but
  that is against a 24-draw ceiling, so it is a floor not a value.
- Only **10 stages (0.9%)** produce exactly one frame; **17 (1.5%)** produce ≤2.
- **Band 7 is the outlier: 2.0 frames per stage, and it holds at 60 draws.**
  Next worst are band 22 (4.0) and band 12 (4.1).

Band 7 (Algebraic Strategy Bridge, 7 stages) produces 37-40 *distinct questions*
out of 40 draws — the math varies fine. What does not vary is the sentence:
every stage has one or two skeletons (`Solve $#$.` / `Find all real $x$ such that
$#$.`). This is a robustness gap against the stated "questions heavily spun"
policy, not a correctness defect, and it is behind the frontier. **File it, do
not fix it.**

Of the 10 single-frame stages, **4 are the `{{SOLVE}}` bug** (5.6, 6.9, 6.10,
6.11 — repair queue **D-6**). The other 6 are 6.6.4, 6.22.1, 6.22.3, 6.22.4,
6.22.5, 7.3.

### 3f.3 What was checked and came back clean

Worth recording so these stop getting re-flagged:

- **`{{SLOT}}` survival into trace steps: zero.** Across 7,008 spun draws, no
  marker survives into any reasoning step. The question side has exactly one
  offender (`{{SOLVE}}`, D-6).
- **Preposition collisions: 1 in 1,008 call sites**, and it is a docstring.
  `queries.py` is fixed — see the D-5 correction in the repair queue.
- **Unexpanded template slots in bands 12-84: 10 hits, all false positives** —
  nested LaTeX braces (`\frac{6}{\sqrt{15}+\sqrt{7}}` closes with `}}`). Real
  count 0, consistent with the 2026-07-25 finding that `{{FIND_QUERY}}` never
  reached training data.
- **Mid-clause capitalisation: 21.5% flagged, essentially all false positives.**
  The top hits are proper nouns (Vieta, Pell, Euler, Lagrange, Catalan, Lean) and
  capitalised family titles spliced into the question (`Number Theory Assembly`,
  `Algebra Proof Leaf`, `Z3 Branch Artifact`). The latter is a route label in the
  question, which §3e rules correct. **Do not build a capitalisation detector; it
  is the wrong instrument.**
- **Ungrounded questions: 0.3% (12-84), 0.6% (1-11)** by the crude
  numeral/relation/`$` test — 2 stages each side (26.4, 79.3; 2.96, 2.97). This
  is a weak test and is *not* a re-measurement of the 2026 ungrounded-question
  work; `scratchpad/groundedness.py` remains the real instrument there.

## 4. Harness implication

The word-problem harness must be able to check every item in §1 and §2 as an atomic.
That is the real coverage requirement — an LLM-authored word problem whose solution
uses an unlisted method cannot be verified, so it either gets rejected or it smears
the manifold.

Two consequences:
1. **§1 and §2 define the harness's checkable vocabulary.** Build order should
   prioritize breadth of *methods* over depth within any one method, because an
   unchecked method blocks a whole class of word problems.
2. **§3 is not a checkable list in the same way** — it is the encoder, and its
   correctness is judged by whether it lands on a valid §1/§2 path. That is the
   constraint to enforce mechanically: reject any generated word problem whose
   solution path uses an edge outside the taught closure.
