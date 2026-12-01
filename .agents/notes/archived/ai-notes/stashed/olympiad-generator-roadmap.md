# Olympiad Math Generator Roadmap

## Design Principles

### 1. Symbolic Scratchpads Only

Scratchpads are pure math notation — zero natural language. This is proven:
- Carry masks (`C:0011100`) reduced 4-digit multiplication convergence from 120k to 25k steps
- NLP annotations ("Multiply first:", "Base case:") are noise that forces memorization
- The model learns reasoning *structure* from step patterns, not from English labels

**When structure markers are needed, use symbols, not words:**

```
BAD (NLP noise):
<|1|> Base case: n=1. LHS = 1, RHS = 1(2)/2 = 1
<|2|> Assume true for k: 1+2+...+k = k(k+1)/2
<|3|> Show for k+1: k(k+1)/2 + (k+1) = (k+1)(k+2)/2

GOOD (symbolic structure):
<|1|> n = 1 → 1 = 1(2)/2 = 1 ✓
<|2|> k → 1 + 2 + ... + k = k(k+1)/2
<|3|> k(k+1)/2 + (k+1) = (k+1)(k/2 + 1) = (k+1)(k+2)/2 ✓
```

`✓` is a signal marker (like `C:0011`). `→` denotes transformation. The step numbering
IS the induction structure — the model learns the shape, not a label describing the shape.

NLP only becomes unavoidable when expressing a non-computable *choice* — "consider the
case where..." or "apply pigeonhole to..." That's Tier 3 territory; avoid it as long as
possible.

### 2. Step-Level Verification (Not Post-Hoc)

Current generators produce `(question, [step_1, ..., step_n], answer)` where each step
is correct *by construction*. This is what makes the signal strong.

**Wrong approach:** Generate with LLM → verify final answer with SymPy → keep if correct.
This reintroduces noise because intermediate steps can be wrong even when the answer is right.

**Right approach:** Generate operands → compute via algorithm → record each intermediate →
format as steps. SymPy's role is *inside* the generator, not as a post-hoc filter.

### 3. Build on Existing Patterns

Every new generator should reuse proven scratchpad patterns:
- Long division steps → Euclidean algorithm steps → polynomial division steps
- Place-value multiplication → polynomial term multiplication
- Carry/borrow masks → modular reduction chains

Extend, don't reinvent.


## Verification Architecture

### Primary Tools

| Tool | Use For | How |
|------|---------|-----|
| **SymPy** | Algebra, calculus, number theory | `sympy.simplify()`, `sympy.solve()`, `sympy.mod_inverse()` |
| **Z3** | Integer constraints, Diophantine | SMT solver for constraint satisfaction |
| **Built-in** | Arithmetic (already working) | Python `int` arithmetic is exact |

### Per-Step Verification Pattern

```python
def _mod_exp_steps(base: int, exp: int, mod: int) -> list[ReasoningStep]:
    """Each step computed and verified inline, not post-hoc."""
    steps = []
    # Repeated squaring: base^(2^k) mod m
    current = base % mod
    for bit in bin(exp)[2:]:
        current = (current * current) % mod  # SymPy unnecessary — int arithmetic exact
        steps.append(ReasoningStep(
            content=f"${prev}^2 = {squared} ≡ {current} (mod {mod})$",
            operation="square_reduce"
        ))
    return steps
```

SymPy becomes necessary when operations aren't simple integer arithmetic:
- Polynomial GCD
- Symbolic factorization
- Verifying algebraic identities

Z3 is for constraint problems where you need to verify that a *set* of conditions is
satisfiable or that a solution is unique.


## Generator Tiers

### Tier 1: Fully Algorithmic (Build Next)

Every step is deterministic. SymPy/Z3 verifies each intermediate. Massive volume (100K+
problems per topic).

**Modular Arithmetic Chains**
- Modular exponentiation via repeated squaring
- Modular inverse via extended Euclidean
- Congruence system solving (CRT)
- Fermat/Euler theorem applications

```
<|1|> 7³ = 343
<|2|> 343 mod 13 → 343 = 26 × 13 + 5 → ≡ 5
<|3|> 5² = 25
<|4|> 25 mod 13 → 25 = 1 × 13 + 12 → ≡ −1
<|5|> 7¹² ≡ (−1)² = 1 (mod 13)
<|6|> 100 = 12 × 8 + 4
<|7|> 7¹⁰⁰ ≡ 1⁸ × 7⁴ ≡ 7⁴ (mod 13)
<|8|> 7⁴ = 2,401
<|9|> 2,401 mod 13 → 2,401 = 184 × 13 + 9 → ≡ 9
```

Each line is a division-with-remainder — reuses existing `_make_long_division_steps` skeleton.

**GCD / Euclidean Algorithm**
- Direct extension of long division
- Each step is division-with-remainder, chained
- Extended Euclidean records back-substitution coefficients

```
<|1|> gcd(252, 105)
<|2|> 252 = 2 × 105 + 42
<|3|> 105 = 2 × 42 + 21
<|4|> 42 = 2 × 21 + 0
<|5|> gcd = 21
```

**Polynomial Expansion/Factoring**
- PlaceValueMultiplicationStrategy decomposes by place values
- Polynomial multiplication decomposes by terms — same structure
- SymPy verifies: `expand(result) == original`

```
<|1|> (x + 3)(x² − 2x + 5)
<|2|> x × x² = x³
<|3|> x × (−2x) = −2x²
<|4|> x × 5 = 5x
<|5|> 3 × x² = 3x²
<|6|> 3 × (−2x) = −6x
<|7|> 3 × 5 = 15
<|8|> x³ + (−2x² + 3x²) + (5x − 6x) + 15
<|9|> = x³ + x² − x + 15
```

**Linear Diophantine Equations**
- Builds on GCD (extended Euclidean)
- `ax + by = c` solvable iff `gcd(a,b) | c`
- Solution via back-substitution from Euclidean steps

**Combinatorial Identities**
- Pascal's identity chains: C(n,k) = C(n-1,k-1) + C(n-1,k)
- Binomial theorem expansions (arithmetic with binomial coefficients)
- Inclusion-exclusion with explicit set arithmetic

**Functional Equations (Substitution Chains)**
- Substitute x=0, x=1, x=y, x=-y systematically
- Each substitution produces a verifiable equation
- Chain substitutions to derive f(x)

```
<|1|> f(x+y) = f(x) + f(y) + 2xy
<|2|> x = 0, y = 0 → f(0) = f(0) + f(0) + 0 → f(0) = 0
<|3|> y = x → f(2x) = 2f(x) + 2x²
<|4|> x = 1 → f(2) = 2f(1) + 2
```


### Tier 2: Semi-Algorithmic (Template-Driven)

Problem structure is templated but parameter selection requires care. 10K-50K problems
per topic. SymPy verifies final results; intermediate steps follow template patterns.

**Coordinate Geometry**
- Distance, midpoint, area via determinant formula
- Circle/line intersection via substitution
- Each step is algebraic manipulation → SymPy verifies

**Sequence/Recursion Problems**
- Compute terms from recurrence relation
- Closed-form derivation via characteristic equation
- Each term is verifiable

**Inequality Applications (Standard Inequalities)**
- AM-GM, Cauchy-Schwarz, rearrangement
- The *computation after applying* the inequality is Tier 1
- The *choice of which inequality* is the template part
- Generate problems where the inequality to apply is implicit in the structure

**Systems of Equations**
- Gaussian elimination steps (extend existing addition/subtraction traces)
- Substitution chains
- Each step is algebraic → SymPy verifies


### Tier 3: Hard to Synthesize (Future/Hybrid)

Requires non-algorithmic insight. NLP may be unavoidable for expressing choices.
Low volume, possibly supplemented with curated real competition problems.

**Synthetic Geometry**
- Angle chasing requires spatial reasoning
- Workaround: coordinate geometry reduction (move to Tier 2)
- Or: GeoGebra constraint generation → symbolic verification

**Existence Proofs**
- Pigeonhole principle needs construction insight
- Workaround: template common constructions, parameterize

**Creative Number Theory**
- Infinite descent, clever modular arguments
- Template common proof skeletons, fill with random instances


## Build Order

Priority based on: signal quality, verification ease, Olympiad coverage, reuse of
existing infrastructure.

| Priority | Topic | Builds On | Verification | Est. Volume |
|----------|-------|-----------|-------------|-------------|
| 1 | Modular arithmetic | Division, arithmetic | Python int | 100K+ |
| 2 | GCD / Euclidean algorithm | Long division | Python int | 100K+ |
| 3 | Polynomial manipulation | Place-value multiplication | SymPy | 100K+ |
| 4 | Linear Diophantine | GCD | SymPy | 50K+ |
| 5 | Combinatorial identities | Arithmetic | Python int | 50K+ |
| 6 | Functional equations | Substitution templates | SymPy | 10K+ |
| 7 | Coordinate geometry | Algebra | SymPy | 20K+ |
| 8 | Inequality chains | Algebra | SymPy + Z3 | 20K+ |
| 9 | Systems of equations | Add/sub traces | SymPy | 50K+ |


## Token Budget Considerations

Current budget: 350 tokens preferred, 420 upper limit (seq_len=512).

Modular exponentiation chains and polynomial multiplications will be longer than
basic arithmetic. Options:

1. **Compress multi-step reductions into single lines** where the sub-computation
   is already mastered:
   ```
   # Instead of 3 lines for one mod reduction:
   <|2|> 343 mod 13 → 26 × 13 + 5 → ≡ 5
   ```

2. **Graduate seq_len with curriculum** — early stages stay at 512, later stages
   increase to 768 or 1024 as problems naturally require more tokens.

3. **Simplification as complexity grows** (per CLAUDE.md guidelines) — once the
   model has mastered sub-operations, abbreviate them in traces for compound problems.


## Coverage Gap Analysis

Olympiad math breaks into roughly:

| Domain | % of Competition Problems | Synthetic Coverage | Notes |
|--------|--------------------------|-------------------|-------|
| Number theory (computational) | 25% | High (Tier 1) | Mod arithmetic, GCD, Diophantine |
| Algebra | 25% | High (Tier 1-2) | Polynomials, systems, sequences |
| Combinatorics | 20% | Medium-High (Tier 1-2) | Enumeration high, existence low |
| Geometry | 20% | Medium (Tier 2) | Coordinate yes, synthetic hard |
| Inequalities | 10% | Medium (Tier 1-2) | Application yes, selection harder |

Tiers 1-2 cover roughly 80% of Olympiad problem types by volume.


## Training Pipeline

The full pipeline has four phases, ordered to maximize signal at each stage:

### Phase 1: Exhaust Symbology
Train on all synthetic symbolic scratchpad data (Tiers 1-2). The model learns to
*do* math — execute operations, follow algorithmic steps, recognize patterns. Zero
natural language. Maximum signal-to-noise ratio.

This is the current work: arithmetic curriculum, then number theory, algebra,
combinatorics, coordinate geometry, etc. All with symbolic scratchpads.

### Phase 2: NLP Onboarding
Transition the model to understanding natural language while curriculum-loading math
to maintain fluency. The model learns to *read* math — parse word problems, understand
mathematical notation in prose context.

The mathematical foundation is locked in from Phase 1, so NLP noise can't degrade it.
Language and math are learned sequentially, never simultaneously.

### Phase 3: Math Text Pretraining
Light pretraining focused on mathematical texts (textbooks, expository math writing).
The model learns to *understand* mathematical concepts — definitions, theorem statements,
proof structures — building on its already-solid computational base.

### Phase 4: Competition Training
Train on real Olympiad problems (AMC, AIME, USAMO, IMO). By this point, the model
already knows how to execute every computational technique. Competition samples teach
problem *selection* — which tool to reach for when the problem doesn't say which one.

This is NOT fine-tuning as a crutch for topics we couldn't generate synthetically.
It's the capstone phase where the model learns to apply its deep computational fluency
to unstructured, insight-requiring problems.

### Why This Ordering Matters

Natural language is noise when the model is learning math and language simultaneously.
But it's signal when the mathematical foundation is already solid. Phase 1 builds the
engine. Phase 2 builds the interface. Phase 3 builds conceptual understanding. Phase 4
applies all three.


## Relationship to Research Hypothesis

The research question is: *Does neural long-term memory (TitanMAC) accelerate
mathematical reasoning convergence vs. vanilla transformers?*

Phase 1 (symbolic exhaustion) is sufficient to test this. If TitanMAC shows faster
convergence on modular arithmetic chains than blueberry, that validates the hypothesis.
Phases 2-4 are the path to a competitive math solver, not requirements for the
research question.
