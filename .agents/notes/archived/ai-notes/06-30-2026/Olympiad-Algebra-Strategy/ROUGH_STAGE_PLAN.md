# Olympiad Algebra Strategy Rough Stage Plan

## Current Boundary

Stage 5/6 should remain the school-algebra substrate:

- manipulation
- equations and inequalities
- functions and transformations
- rational/radical/exponential/log work
- sign charts
- Vieta/discriminant/parameter basics
- identities
- modeling
- scientific notation/significant figures
- 5-7 digit arithmetic traces

Do not overload Stage 6 with contest strategy. Stage 6 should make the tools automatic. Later stages should teach when to choose the tools.

## Proposed Later Algebra Strategy Phases

### Algebra Strategy 1: Substitution And Reparameterization

Goal: teach recognition of expressions that become simple after a change of variable.

Coverage:

- direct substitution: let `u = x + a`, `u = x^2`, `u = x + 1/x`
- reciprocal substitutions
- symmetric substitutions: `s = x + y`, `p = xy`
- reducing quadratics in disguise
- converting nested expressions into a smaller equation

Trace style:

- bind substitution
- rewrite target
- solve reduced form
- back-substitute
- filter invalid roots

### Algebra Strategy 2: Hidden Factorization

Goal: move beyond applying named identities to discovering factorable structure.

Coverage:

- grouping by structure, not by order
- adding/subtracting zero to expose factors
- difference of squares inside larger expressions
- sum/difference of cubes in disguised form
- Sophie Germain-style factorization
- rational root / factor theorem as a search tool

Trace style:

- identify target pattern
- transform expression
- factor
- verify by expansion or root check

### Algebra Strategy 3: Symmetric Polynomial And Root Tactics

Goal: use Vieta and elementary symmetric expressions as a reasoning language.

Coverage:

- express `a^2+b^2`, `a^3+b^3`, `(a-b)^2` from `s=a+b`, `p=ab`
- construct equations from transformed roots
- parameter constraints from root sums/products
- discriminant plus Vieta combined
- cyclic/symmetric expression simplification

Trace style:

- bind elementary symmetric terms
- rewrite requested expression
- substitute
- simplify

### Algebra Strategy 4: Inequality And Bounding Algebra

Goal: teach algebraic lower/upper bounds before full olympiad inequality machinery.

Coverage:

- completing square for nonnegativity
- AM-GM in controlled numeric/symbolic forms
- Cauchy/CS in simple two-term and three-term forms
- monotonicity and endpoint checking
- bounding with sign charts
- equality-case tracking

Trace style:

- choose bound form
- apply bound
- compute equality case
- compare to target

### Algebra Strategy 5: Functional Equations

Goal: introduce controlled substitution patterns for equations involving functions.

Coverage:

- plug special values: `x=0`, `x=1`, `y=0`, `y=x`
- isolate constants like `f(0)`
- symmetry swaps: compare `(x,y)` and `(y,x)`
- linear-affine solutions
- finite-domain function tables before open symbolic forms

Trace style:

- select substitution
- derive constraint
- repeat with second substitution
- solve for function form
- verify by substitution

### Algebra Strategy 6: Complex Roots And Algebraic Structure

Goal: connect Algebra 2 complex arithmetic to root behavior and contest algebra.

Coverage:

- conjugate-root pairs
- modulus/argument basics where useful
- roots of unity identities
- polynomial roots with complex factors
- geometric sums from roots of unity

Trace style:

- bind conjugates or root-of-unity relation
- transform polynomial/expression
- simplify using known identity

### Algebra Strategy 7: Multi-Branch Parameter Reasoning

Goal: teach casework as a first-class algebra skill.

Coverage:

- parameter values for root count
- absolute value cases
- denominator restrictions
- sign-dependent inequalities
- degenerate leading coefficient cases
- systems with no/one/infinite solutions

Trace style:

- enumerate cases
- solve each case
- check restrictions
- combine valid parameter sets

### Algebra Strategy 8: Contest Algebra Synthesis

Goal: mix the strategies after each has its own controlled ladder.

Coverage:

- AMC-style single-strategy problems
- AIME-style multi-step algebra problems
- mixed substitution plus factorization
- Vieta plus parameter cases
- inequality plus equality case
- function equation plus polynomial identity

Trace style:

- minimal natural language in trace
- explicit strategy bind
- dense symbolic steps
- final validation/check line where roots/restrictions may be lost

## Implementation Guidance

- These phases should come after current Stage 6 training feedback unless the model clearly needs a bridge earlier.
- Add each strategy as a stepped ladder, not as contest problems first.
- Keep edge-case weighting:
  - zeros
  - `±1`
  - repeated roots
  - denominator exclusions
  - equality cases
  - degenerate parameters
  - magnitude borders
- Do not add broad NLP until the symbolic trace form is proven.
- Do not use Lean/Z3 as a trace author for these first. Use them as verifiers or sample filters once the hand-authored trace grammar is stable.

## Current Recommendation

Move on after Stage 6. Do not add these strategy phases before the next training run unless trace inspection finds a clear, cheap defect.

The next useful signal is model behavior:

- Does it learn Stage 6.17-6.22 at expected speed?
- Does large-number trace length help?
- Do sign charts and parameter cases stick?
- Does compact modeling introduce too much language noise?
- Do scientific notation and sig-fig traces format consistently?

Training feedback should decide which strategy phase gets implemented first.
