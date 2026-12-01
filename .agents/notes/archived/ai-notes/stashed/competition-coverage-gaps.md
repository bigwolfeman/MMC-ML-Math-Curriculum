# Competition Math Coverage Gap Analysis

Cross-referenced from: exhaustive Olympiad math topic research (AoPS, Evan Chen, competition
syllabi, etc.) against full generator inventory (160 registered generators).

Last updated: 2026-02-09

## Generator Inventory Summary

| Domain | Stage(s) | Generators | Substage Status |
|--------|----------|------------|-----------------|
| Arithmetic | 0, 2 | 73 (V2, config-driven) | 32 substages, **COMPLETE** |
| Fractions | 3 | 34 (V2, config-driven) | 15 substages, **COMPLETE** |
| Decimals | 4 | 5 (legacy only) | 6 substages defined, **NOT IMPLEMENTED** |
| Pre-Algebra | 5 | 8 (legacy) | 5 substages defined, **NOT IMPLEMENTED** |
| Algebra | 6 | 10 (legacy) | 8 substages defined, **NOT IMPLEMENTED** |
| Number Theory | 7 | 11 (legacy) | 7 substages defined, **NOT IMPLEMENTED** |
| Combinatorics | 8 | 4 (legacy) | No substages |
| Geometry | 9 | 9 (legacy) | No substages |
| Advanced Math | 10 | 0 | Not started |
| Competition AMC | 11 | 0 | Not started |
| AIME Level | 12 | 0 | Not started |
| **Total** | | **160** | |

"Legacy" = old-style generators not using V2 config system (no ShapeMatrix, no difficulty
tiers, no OperandShape). These work but lack the progressive complexity and commutative
coverage of V2 generators.

---

## I. NUMBER THEORY

### Currently Implemented (Legacy, Stage 7)

| Topic | Generator(s) | Quality |
|-------|-------------|---------|
| Divisibility tests (2,3,4,5,6,8,9,10,11) | `divisibility_test` | Legacy |
| Prime identification | `is_prime` | Legacy |
| Prime factorization | `prime_factorization` | Legacy |
| GCD computation | `gcd` | Legacy |
| LCM computation | `lcm` | Legacy |
| Basic modular arithmetic (add, sub, mul mod n) | `modular_arithmetic` | Legacy |
| Linear congruences | `modular_equation` | Legacy |

### Planned in Roadmap (Tier 1, not yet staged)

| Topic | Comp. Level | Generatable? | Builds On |
|-------|-------------|-------------|-----------|
| Modular exponentiation (repeated squaring) | AIME, AMC 12 | Yes | Division, mod |
| Extended Euclidean / modular inverse | AIME | Yes | GCD |
| Chinese Remainder Theorem (CRT) | AIME | Yes | Mod arithmetic |
| Fermat's Little Theorem applications | AIME | Yes | Mod arithmetic |
| Euler's theorem applications | AIME | Yes | Totient |
| Linear Diophantine equations (ax+by=c) | AIME | Yes | GCD, ext. Euclidean |

### GAP: Not Planned, Not Implemented

#### Tier 1 (Fully Algorithmic)

| Topic | Comp. Level | Notes |
|-------|-------------|-------|
| Euler's totient function phi(n) | AIME, USAMO | Compute from prime factorization |
| Wilson's theorem | AIME | Verification by computation |
| Divisor functions (count, sum of divisors) | AMC 12, AIME | sigma(n), tau(n) from factorization |
| Divisibility tricks (7, 11, 13) | AMC 8/10 | Algorithmic rules |
| Base conversion (binary, octal, hex, arbitrary) | AMC 10/12, AIME | Repeated division algorithm |
| Digit sum properties | AMC 8/10 | Mod 9 arithmetic |
| Digit problems (digit manipulation) | AMC 10/12 | Place value algebra |
| Legendre's formula (v_p(n!)) | AIME | Summation formula |
| p-adic valuation (v_p notation) | AIME, USAMO | Factor counting |
| Pythagorean triples (generation, classification) | AMC 10/12, AIME | Parametric formulas |
| SFFT (Simon's Favorite Factoring Trick) | AIME | Algebraic rearrangement |
| Lifting the Exponent Lemma (LTE) | AIME, USAMO | Algorithmic application |
| Sieve of Eratosthenes | AMC 8/10 | Algorithm |
| Bertrand's postulate (concept) | USAMO | Concept, not proof |
| Arithmetic functions (Mobius, Dirichlet convolution) | USAMO, Putnam | Computation |

#### Tier 2 (Template-Driven)

| Topic | Comp. Level | Notes |
|-------|-------------|-------|
| Quadratic residues / Legendre symbol | USAMO, IMO | Need algebraic framework |
| Primitive roots / order mod n | USAMO, IMO | Template + verification |
| Pell's equation | AIME, USAMO | Continued fraction algorithm |
| Hensel's lemma | IMO, Putnam | p-adic lifting |
| Cyclotomic polynomials | USAMO, IMO | SymPy can handle |

#### Tier 3 (Insight Required)

| Topic | Comp. Level | Notes |
|-------|-------------|-------|
| Infinite descent | USAMO, IMO | Proof technique, not computation |
| Vieta jumping | USAMO, IMO | Creative technique |
| Parity arguments | USAMO, IMO | Problem-specific insight |
| Bounding arguments | AIME, USAMO | Problem-specific |

---

## II. ALGEBRA

### Currently Implemented (Legacy, Stages 5-6)

| Topic | Generator(s) | Quality |
|-------|-------------|---------|
| Variable evaluation | `variable_evaluation` | Legacy |
| One-step linear equations | `linear_equation_one_step` | Legacy |
| Two-step linear equations | `linear_equation_two_step` | Legacy |
| Quadratic factoring (positive, mixed, negative, zero root) | `quadratic_factoring` | Legacy |
| Quadratic formula (integer, rational) | `quadratic_formula` | Legacy |
| Polynomial expansion (FOIL, binomial squares, diff. of squares) | `polynomial_expansion` | Legacy |
| Polynomial factoring (trinomial, diff. of squares, perfect square, GCF) | `polynomial_factoring` | Legacy |
| Systems of equations (substitution, elimination) | `systems_of_equations` | Legacy |

### Planned in Roadmap (not yet staged)

| Topic | Comp. Level | Generatable? |
|-------|-------------|-------------|
| Polynomial manipulation (advanced) | AMC 12, AIME | Yes (SymPy) |
| Functional equations (substitution chains) | AIME, USAMO | Template-based |
| Inequality chains (AM-GM, Cauchy-Schwarz) | AIME, USAMO | Template-based |

### GAP: Not Planned, Not Implemented

#### Polynomials (Tier 1)

| Topic | Comp. Level | Notes |
|-------|-------------|-------|
| Polynomial long division | AMC 12, AIME | Extension of long division algorithm |
| Synthetic division | AMC 12 | Simplified polynomial division |
| Remainder theorem / Factor theorem | AMC 12, AIME | Direct application |
| Rational Root Theorem | AMC 12 | Algorithmic search |
| **Vieta's formulas (sums/products of roots)** | **AIME 15%, AMC 12** | **HIGH PRIORITY** |
| Newton's identities (power sums) | AIME, USAMO | Recursive computation |
| Symmetric polynomials | USAMO, IMO | Template-based |
| Elementary symmetric polynomials | USAMO | Algorithmic |
| Descartes' Rule of Signs | AMC 12 | Sign counting |
| Sophie Germain identity | AIME | Factoring template |
| Sum/difference of powers factorization | AMC 12, AIME | Templates |
| Degree arguments | USAMO | Concept |
| Homogenization | USAMO, IMO | Technique |

#### Complex Numbers (Tier 1)

| Topic | Comp. Level | Notes |
|-------|-------------|-------|
| Basic operations (add, sub, mul, div) | AMC 12, AIME | Arithmetic |
| Complex conjugate | AMC 12 | Definition |
| Modulus and argument | AMC 12, AIME | Computation |
| Polar form (r*e^(itheta)) | AMC 12, AIME | Conversion |
| De Moivre's theorem | AMC 12, AIME | Algorithmic |
| Roots of unity (nth roots) | AMC 12, AIME | Formula |
| Euler's formula | AMC 12 | Identity |
| Conjugate root theorem | AMC 12 | Application |
| Geometry with complex numbers (rotation, reflection) | AIME, USAMO | Template |

#### Exponentials & Logarithms (Tier 1)

| Topic | Comp. Level | Notes |
|-------|-------------|-------|
| Laws of exponents | AMC 10/12 | Rules |
| Exponent rules and radical simplification | AMC 10/12 | Algorithmic |
| Nested radicals | AMC 12, AIME | Denesting formulas |
| Logarithm rules (product, quotient, power) | AMC 12 | Rules |
| Change of base formula | AMC 12, AIME | Identity |
| Exponential equations | AMC 12, AIME | Symbolic solve |
| Logarithmic equations | AMC 12, AIME | Symbolic solve |

#### Sequences & Series (Tier 1)

| Topic | Comp. Level | Notes |
|-------|-------------|-------|
| Arithmetic sequences (nth term, sum) | AMC 10/12, AIME | Formula |
| Geometric sequences (nth term, finite/infinite sum) | AMC 10/12, AIME | Formula |
| Telescoping series | AMC 12, AIME | Cancellation pattern |
| Sigma notation / partial sums | AMC 10/12 | Notation |
| Summation formulas (sum of k, k^2, k^3) | AMC 12, AIME | Formulas |
| Arithmetico-geometric series | AIME | Hybrid technique |
| Recurrence relations (linear) | AIME, USAMO | Characteristic equation |
| Fibonacci / Lucas numbers | AIME | Specific sequences |
| Triangular, square, pentagonal numbers | AMC 10/12 | Formulas |
| Catalan numbers | AIME, Putnam | Computation |

#### Functional Equations (Tier 2)

| Topic | Comp. Level | Notes |
|-------|-------------|-------|
| Cauchy's equations (f(x+y)=f(x)+f(y), etc.) | USAMO, IMO | Template substitutions |
| Strategic substitution (x=0, x=1, x=y, x=-y) | AIME, USAMO | Algorithmic chain |
| Injectivity/surjectivity arguments | USAMO, IMO | Proof-like |
| Even/odd decomposition | USAMO | Technique |
| Involutory functions | USAMO, IMO | Template |
| Jensen's functional equation | IMO | Template |

#### Inequalities (Tier 1-2)

| Topic | Comp. Level | Notes |
|-------|-------------|-------|
| Triangle inequality | AMC 10/12 | Direct |
| AM-GM (basic and weighted) | AMC 12, AIME, USAMO | Template |
| GM-HM inequality | AIME | Template |
| Power Mean inequality | AIME, USAMO | Template |
| Cauchy-Schwarz inequality | AIME, USAMO | Template |
| Rearrangement inequality | USAMO | Template |
| Jensen's inequality | USAMO, IMO | Template |
| Schur's inequality | USAMO, IMO | Template |
| Muirhead's inequality | USAMO, IMO | Template |
| Karamata's (majorization) | IMO | Template |
| Nesbitt's inequality | AIME | Template |
| Holder's inequality | IMO, Putnam | Template |
| Minkowski inequality | IMO, Putnam | Template |
| SOS (Sum of Squares) method | USAMO, IMO | Algebraic technique |
| Convexity arguments | USAMO, IMO | Template |

#### Other Algebra (Tier 1)

| Topic | Comp. Level | Notes |
|-------|-------------|-------|
| Floor/ceiling functions | AIME, USAMO | Computation |
| Fractional part {x} | AIME | Computation |
| Hermite's identity | AIME | Identity |
| Beatty sequences | AIME | Computation |
| Absolute value equations/inequalities | AMC 10/12 | Casework |
| Rational functions / partial fractions | AMC 12, AIME | Algebraic decomposition |
| Non-linear systems | AIME | Substitution/elimination |
| Symmetric systems | AIME, USAMO | Template |

---

## III. COMBINATORICS

### Currently Implemented (Legacy, Stage 8)

| Topic | Generator(s) | Quality |
|-------|-------------|---------|
| Multiplication principle / sequential counting | `basic_counting` | Legacy |
| Permutations (nPr, factorial) | `permutation` | Legacy |
| Combinations (nCr, binomial coefficient) | `combination` | Legacy |
| Basic probability (dice, selection) | `basic_probability` | Legacy |

### Planned in Roadmap (not yet staged)

| Topic | Comp. Level | Generatable? |
|-------|-------------|-------------|
| Pascal's identity chains | AMC 10/12, AIME | Yes |
| Binomial theorem expansions | AMC 12, AIME | Yes |
| Inclusion-exclusion principle | AMC 10/12, AIME | Yes |

### GAP: Not Planned, Not Implemented

#### Counting Techniques (Tier 1)

| Topic | Comp. Level | Notes |
|-------|-------------|-------|
| **Complementary counting** | **AMC 10/12, AIME** | **HIGH PRIORITY** |
| **Casework enumeration** | **AMC 10/12, AIME 20%** | **HIGH PRIORITY** |
| **Stars and bars** | **AMC 12, AIME** | **HIGH PRIORITY** |
| Circular permutations | AMC 12, AIME | Formula |
| Permutations with identical objects | AMC 12, AIME | Multinomial |
| **Derangements (!n)** | **AIME** | PIE formula |
| Multinomial coefficients / multinomial theorem | AMC 12, AIME | Extension of binomial |
| Hockey stick identity | AIME | Identity |
| Vandermonde's identity | AIME | Identity |
| Other combinatorial identities | AIME, USAMO | Template |
| Overcounting and correction | AMC 10/12 | Technique |
| Bijection arguments | USAMO, IMO | Proof technique |
| Integer partitions | AIME | Computation |

#### Probability (Tier 1)

| Topic | Comp. Level | Notes |
|-------|-------------|-------|
| **Conditional probability P(A|B)** | **AMC 10/12, AIME** | **HIGH PRIORITY** |
| **Expected value E[X]** | **AMC 12, AIME** | **HIGH PRIORITY** |
| Bayes' theorem | AIME | Formula |
| Law of total probability | AIME | Formula |
| Linearity of expectation | AIME, USAMO | Technique |
| Indicator random variables | AIME | Technique |
| **Geometric probability** | **AMC 10/12, AIME** | Area/length-based |
| Variance / standard deviation | Putnam | Computation |

#### Graph Theory (Tier 1-2)

| Topic | Comp. Level | Notes |
|-------|-------------|-------|
| Vertices, edges, degree, handshaking lemma | AIME | Basic concepts |
| Paths, cycles, connected graphs | AIME | Basic concepts |
| Trees, spanning trees | AIME | Counting |
| Eulerian paths/circuits | AIME | Algorithm |
| Graph coloring / chromatic number | AIME, USAMO | Template |
| Bipartite graphs | USAMO | Structure |
| Complete graphs K_n | AIME | Counting |
| Planar graphs, Euler's formula (V-E+F=2) | AIME | Formula |
| Matching / Konig's theorem | USAMO | Theorem |
| Hamiltonian paths | AIME | Algorithm |

#### Game Theory (Tier 2)

| Topic | Comp. Level | Notes |
|-------|-------------|-------|
| Nim (XOR strategy) | AIME, USAMO | Algorithm |
| Sprague-Grundy theory / Grundy numbers | USAMO, IMO | Algorithm |
| Winning vs losing positions | AIME | Backward induction |
| Strategy stealing | USAMO | Proof technique |
| Symmetry arguments | USAMO | Technique |

#### Advanced Combinatorics (Tier 2-3)

| Topic | Comp. Level | Notes |
|-------|-------------|-------|
| Generating functions (OGF, EGF) | USAMO, IMO, Putnam | Powerful technique |
| Burnside's lemma | IMO, Putnam | Group action counting |
| Polya enumeration theorem | Putnam | Extension of Burnside |
| Catalan numbers | AIME, Putnam | Computation |
| Stirling numbers (first, second kind) | Putnam | Computation |
| Bell numbers | Putnam | Computation |
| Ramsey theory / R(m,n) | IMO | Existence proofs |
| **Pigeonhole principle (basic + generalized)** | **AMC 10+, AIME, USAMO** | **Existence arguments** |
| Invariants and monovariants | USAMO, IMO | Proof technique |
| Coloring arguments (checkerboard, etc.) | USAMO, IMO | Technique |
| Extremal principle | USAMO, IMO | Proof technique |

---

## IV. GEOMETRY

### Currently Implemented (Legacy, Stage 9)

| Topic | Generator(s) | Quality |
|-------|-------------|---------|
| Pythagorean theorem (find hypotenuse, find leg) | `pythagorean_theorem` | Legacy |
| Similar triangles (find side, scale factor) | `similar_triangles` | Legacy |
| Distance formula | `distance_formula` | Legacy |
| Midpoint formula | `midpoint_formula` | Legacy |
| Slope formula | `slope_formula` | Legacy |
| Angle sum (triangle, quad, polygon) | `angle_sum` | Legacy |
| Complementary/supplementary angles | `complementary_supplementary` | Legacy |
| Area (rectangle, triangle, circle) | `geometry_area` | Legacy |
| Perimeter (rectangle, square, triangle) | `geometry_perimeter` | Legacy |

### GAP: Not Planned, Not Implemented

#### Triangles (Tier 1-2)

| Topic | Comp. Level | Notes |
|-------|-------------|-------|
| **Special triangles (30-60-90, 45-45-90)** | **AMC 8/10/12** | **Tier 1, critical for AMC** |
| Congruence (SSS, SAS, ASA, AAS, HL) | AMC 10/12 | Rule application |
| Similarity (AA, SAS, SSS) / ratio of areas | AMC 10/12, AIME | Ratio computation |
| **Triangle centers: centroid** | **AMC 10/12, AIME** | 2:1 ratio, computable |
| Triangle centers: incenter (inscribed circle) | AIME | Computation |
| Triangle centers: circumcenter (circumscribed circle) | AIME | Computation |
| Triangle centers: orthocenter (altitudes) | AIME | Computation |
| Euler line (O, G, H collinear) | AIME, USAMO | Theorem |
| Nine-point circle | USAMO | Advanced concept |
| Excenters / excircles | USAMO | Advanced |
| Midsegment theorem | AMC 10 | Direct |
| **Heron's formula** | **AMC 12, AIME** | **Computation** |
| **Angle bisector theorem** | **AMC 12, AIME** | **Ratio computation** |
| **Ceva's theorem** | **AIME, USAMO** | Concurrency |
| **Menelaus' theorem** | **AIME, USAMO** | Collinearity |
| **Stewart's theorem** | **AIME** | Cevian length |
| Simson line | USAMO | Configuration |
| Pedal triangle | USAMO, IMO | Construction |
| Orthic triangle | USAMO | Construction |

#### Circles (Tier 1-2) -- CRITICAL GAP

| Topic | Comp. Level | Notes |
|-------|-------------|-------|
| **Inscribed angle theorem** | **AMC 10/12, AIME** | **CRITICAL: ~20% of AIME geo** |
| Central vs inscribed angles | AMC 10/12 | Core concept |
| **Power of a Point** | **AIME, USAMO** | **CRITICAL** |
| Tangent perpendicular to radius | AMC 10/12 | Basic property |
| Two tangents from external point | AMC 10/12, AIME | Length equality |
| Secant-secant, tangent-secant products | AIME | Power of point |
| **Radical axis / radical center** | **AIME, USAMO** | Computation |
| Incircle (inradius formulas) | AIME | r = Area/s |
| Circumcircle (circumradius formulas) | AIME | R = abc/(4*Area) |
| Excircle formulas | USAMO | Computation |
| **Cyclic quadrilaterals** | **AIME, USAMO** | Opposite angles = 180 |
| **Ptolemy's theorem** | **AIME, USAMO** | |
| Brahmagupta's formula (cyclic quad area) | AIME | Extension of Heron's |
| Miquel's theorem | USAMO | Configuration |
| Monge's theorem | USAMO | Configuration |

#### Quadrilaterals (Tier 1)

| Topic | Comp. Level | Notes |
|-------|-------------|-------|
| Parallelogram properties | AMC 8/10 | Direct |
| Rectangle / Rhombus / Square properties | AMC 8/10 | Direct |
| Trapezoid / Isosceles trapezoid | AMC 10/12 | Area, midline |
| Kite | AMC 10 | Properties |

#### Polygons (Tier 1)

| Topic | Comp. Level | Notes |
|-------|-------------|-------|
| Interior angle sum: (n-2)*180 | AMC 8/10 | Formula (partially covered in angle_sum) |
| Exterior angle sum = 360 | AMC 8/10 | Formula |
| Number of diagonals: n(n-3)/2 | AMC 8/10 | Formula |
| Area of regular polygon | AMC 10/12 | Formula |

#### Trigonometry (Tier 1-2) -- CRITICAL GAP

| Topic | Comp. Level | Notes |
|-------|-------------|-------|
| **sin, cos, tan (right triangle)** | **AMC 10/12** | **CRITICAL: ~20% of AMC 12** |
| csc, sec, cot | AMC 12 | Reciprocal |
| **Unit circle** | **AMC 12, AIME** | Core concept |
| Radian measure | AMC 12 | Conversion |
| Pythagorean identity (sin^2+cos^2=1) | AMC 12 | Identity |
| **Angle addition/subtraction formulas** | **AMC 12, AIME** | sin(A+B), cos(A+B) |
| **Double-angle formulas** | **AMC 12, AIME** | sin(2t), cos(2t) |
| Half-angle formulas | AMC 12, AIME | Formulas |
| Product-to-sum / Sum-to-product | AIME | Identities |
| **Law of Sines** | **AMC 12, AIME** | a/sinA = 2R |
| **Law of Cosines** | **AMC 12, AIME** | c^2 = a^2+b^2-2ab*cosC |
| Trig area formulas (1/2 ab sinC) | AMC 12, AIME | Application |
| Inverse trig functions (arcsin, arccos, arctan) | AMC 12 | Definition |
| Trig equations | AIME | Solve for angle |
| Weierstrass substitution (t=tan(x/2)) | AIME, Putnam | Technique |

#### Coordinate Geometry (Tier 1)

| Topic | Comp. Level | Notes |
|-------|-------------|-------|
| Equation of a line (slope-intercept, point-slope, standard) | AMC 10/12 | Partially covered (slope) |
| Parallel and perpendicular lines | AMC 10/12 | Slope relationship |
| **Distance from point to line** | **AMC 10/12, AIME** | Formula |
| **Shoelace formula** (polygon area from coordinates) | **AMC 12, AIME** | Algorithm |
| Pick's theorem (lattice points) | AIME | Formula |
| Circle equation: (x-h)^2+(y-k)^2=r^2 | AMC 10/12 | Standard form |
| Line/circle intersection | AMC 12, AIME | Substitution |
| Locus problems | AMC 12, AIME | Deriving equations |

#### Conic Sections (Tier 1-2)

| Topic | Comp. Level | Notes |
|-------|-------------|-------|
| Ellipse (standard form, focus/directrix) | AMC 12, AIME | Formula |
| Parabola (vertex, focus, directrix) | AMC 12, AIME | Formula |
| Hyperbola (standard form) | AMC 12, AIME | Formula |
| General conic equation | AIME | Classification |

#### 3D Geometry (Tier 1)

| Topic | Comp. Level | Notes |
|-------|-------------|-------|
| Cube / rectangular prism volume and SA | AMC 8/10 | Formulas |
| Cylinder volume and SA | AMC 10/12 | Formulas |
| Cone volume and SA | AMC 10/12 | Formulas |
| Sphere volume and SA | AMC 10/12 | Formulas |
| Pyramid / tetrahedron volume | AMC 10/12, AIME | V = 1/3 * B * h |
| Cross-sections | AMC 12, AIME | Visualization |
| 3D coordinate geometry / distance | AIME | Extension of 2D |
| Dihedral angles | AIME | Computation |
| Platonic solids | AMC 10/12 | Properties |

#### Transformations (Tier 1-2)

| Topic | Comp. Level | Notes |
|-------|-------------|-------|
| Translation, rotation, reflection | AMC 10/12 | Matrix form |
| Dilation (scaling) | AMC 10/12 | Ratio |
| Symmetry arguments | AMC 10/12, USAMO | Technique |

#### Advanced Synthetic Geometry (Tier 2-3)

| Topic | Comp. Level | Notes |
|-------|-------------|-------|
| Angle chasing (systematic) | AIME, USAMO | Technique |
| Concyclic point identification | AIME, USAMO | Criterion |
| Homothety (spiral similarity) | USAMO, IMO | Transformation |
| **Inversion in a circle** | **USAMO, IMO** | Powerful technique |
| Projective geometry (Pascal's, Brianchon's, Desargues') | IMO | Advanced |
| Cross-ratio / harmonic division | IMO | Projective |
| Pole and polar | IMO | Projective |
| Barycentric coordinates | USAMO, IMO | Computational technique |
| Complex numbers in geometry | USAMO, IMO | Analytic technique |
| Vectors (dot product, cross product, projection) | AMC 12, AIME | Computation |

---

## V. SPECIALIZED TECHNIQUES & PROBLEM-SOLVING

### All Missing (Tier 3 — Proof/Insight Required)

| Topic | Comp. Level | Generatable? |
|-------|-------------|-------------|
| Direct proof | USAMO, IMO | No (NLP required) |
| Proof by contradiction | USAMO, IMO | No |
| Proof by induction (strong/weak) | USAMO, IMO | Template possible |
| Proof by cases/exhaustion | USAMO, IMO | Template possible |
| Extremal principle | USAMO, IMO | No |
| Constructive proofs | USAMO, IMO | No |
| Strategy stealing | USAMO, IMO | No |

---

## VI. MISCELLANEOUS

### All Missing (Tier 1)

| Topic | Comp. Level | Notes |
|-------|-------------|-------|
| **Ratios, proportions** | **AMC 8 20%, AMC 10 15%** | **HIGH PRIORITY** |
| **Percentages** (increase/decrease, compound) | **AMC 8 15%** | **HIGH PRIORITY** |
| Rate-time-distance problems | AMC 8/10 | Word problem template |
| Mixture problems | AMC 8/10 | Weighted average |
| Work rate problems | AMC 8/10 | Rate template |
| Venn diagrams | AMC 8 | Set counting |
| Logic puzzles | AMC 8 | Template |

---

## Coverage by Competition Level

Accurate estimates based on exhaustive topic cross-reference:

| Competition | Current Coverage | With Planned Stages 5-7 | With All Tier 1 | Notes |
|-------------|-----------------|-------------------------|-----------------|-------|
| AMC 8 | 55-60% | 70-75% | 90-95% | Gaps: ratios, percentages, basic probability, 3D shapes |
| AMC 10 | 30-35% | 45-50% | 75-80% | Gaps: circle theorems, trig basics, counting techniques, coordinate geo |
| AMC 12 | 20-25% | 30-35% | 60-70% | Gaps: trig, logs, complex numbers, circles, sequences, conics |
| AIME | 10-15% | 20-25% | 45-55% | Gaps: advanced NT, all geometry, functional eq., game theory |
| USAMO | 5-10% | 10-15% | 20-30% | Gaps: proofs, advanced techniques, olympiad geometry |
| IMO | 3-5% | 5-10% | 15-20% | Creative insight required beyond synthetic generation |

Previous estimates were optimistic. The legacy generators for stages 5-9 exist but (a) don't
use V2 config system (no progressive difficulty), (b) don't have substage progression,
(c) lack scratchpad quality control, and (d) haven't been tested in the actual training pipeline.

---

## Priority Gaps Ranked by Impact

### CRITICAL (>15% of target competitions, algorithmically generatable)

| # | Topic | Competition Coverage | Tier | Builds On |
|---|-------|---------------------|------|-----------|
| 1 | **Trigonometry** (basic through identities) | AMC 12 20%, AIME 15% | 1-2 | Geometry basics |
| 2 | **Circle geometry** (inscribed angles, power of point, cyclic quads) | AIME 20%, AMC 10/12 15% | 1-2 | Coordinate geo |
| 3 | **Counting techniques** (casework, PIE, stars&bars, complementary) | AIME 20%, AMC 10/12 15% | 1 | Basic counting |
| 4 | **Advanced modular arithmetic** (CRT, Fermat, Euler, mod exp) | AIME 25%, AMC 12 15% | 1 | Division, Stage 7 |
| 5 | **Ratios/proportions/percentages** | AMC 8 20%, AMC 10 15% | 1 | Fractions |
| 6 | **Vieta's formulas** | AIME 15%, AMC 12 10% | 1 | Polynomial algebra |
| 7 | **Sequences and series** (arith, geo, telescoping, recursive) | AMC 10/12 15%, AIME 10% | 1 | Algebra |
| 8 | **Probability** (conditional, expected value, geometric) | AMC 10/12 15%, AIME 10% | 1 | Counting |

### HIGH (10-15%, moderate difficulty)

| # | Topic | Competition Coverage | Tier |
|---|-------|---------------------|------|
| 9 | Logarithms & exponentials | AMC 12 10%, AIME 5% | 1 |
| 10 | Complex numbers (arithmetic through De Moivre) | AMC 12 10%, AIME 5% | 1 |
| 11 | Linear Diophantine equations | AIME 15% | 1 |
| 12 | Polynomial division (long, synthetic) | AMC 12 10%, AIME 10% | 1 |
| 13 | Special triangles (30-60-90, 45-45-90) | AMC 8/10/12 | 1 |
| 14 | Coordinate geometry (lines, circles, distance to line) | AMC 10/12 10%, AIME 10% | 1 |
| 15 | 3D geometry (volume, surface area) | AMC 10/12 10% | 1 |
| 16 | Exponents and radicals | AMC 10/12 15% | 1 |
| 17 | Base conversion / digit problems | AMC 10/12 5%, AIME 5% | 1 |
| 18 | Floor/ceiling functions | AIME 10% | 1 |

### MEDIUM (5-10% or harder to generate)

| # | Topic | Competition Coverage | Tier |
|---|-------|---------------------|------|
| 19 | Graph theory basics | AIME 5%, USAMO 10% | 1-2 |
| 20 | AM-GM / Cauchy-Schwarz applications | AIME 15%, USAMO 20% | 2 |
| 21 | Functional equations | AIME 10%, USAMO 15% | 2 |
| 22 | Binomial theorem / identities | AMC 12 5%, AIME 5% | 1 |
| 23 | Triangle theorems (Ceva, Menelaus, Stewart) | AIME 10% | 2 |
| 24 | Conic sections | AMC 12 5%, AIME 5% | 1-2 |
| 25 | Heron's formula / Brahmagupta | AIME 5% | 1 |
| 26 | Game theory (Nim, Sprague-Grundy) | AIME 5%, USAMO 10% | 2 |
| 27 | Shoelace formula / Pick's theorem | AIME 5% | 1 |
| 28 | Derangements | AIME 5% | 1 |
| 29 | LTE (Lifting the Exponent) | AIME 5%, USAMO 10% | 1 |
| 30 | Generating functions | USAMO 10%, Putnam | 2-3 |

---

## Recommended Build Order

### Phase 1: V2-ify Existing Legacy Generators (immediate)

Convert the existing legacy generators (Stages 4-9) to V2 config-driven architecture
with proper scratchpad formats, ShapeMatrix, difficulty tiers. This is prerequisite
infrastructure — the legacy generators work but lack quality for training.

Priority order:
1. Stage 5: Pre-Algebra (variable eval, linear equations) — foundation for all algebra
2. Stage 6: Algebra (quadratics, polynomials, systems)
3. Stage 7: Number Theory (GCD, LCM, primes, modular)
4. Stage 4: Decimals

### Phase 2: Close AMC 8/10 Gaps (Tier 1)

| Topic | Suggested Stage | Builds On |
|-------|----------------|-----------|
| Ratios/proportions/percentages | 4.5 (new) | Fractions (Stage 3) |
| Special triangles (30-60-90, 45-45-90) | 9.x | Basic geometry |
| 3D geometry (volume, SA of standard solids) | 9.x | Area/perimeter |
| Exponents and radicals | 6.x | Arithmetic |
| Quadrilateral properties | 9.x | Angle sum |
| Basic counting improvements (PIE, complementary) | 8.x | Basic counting |
| Basic probability improvements (conditional, expected value) | 8.x | Probability |

### Phase 3: Close AMC 12 / AIME Gaps (Tier 1)

| Topic | Suggested Stage | Builds On |
|-------|----------------|-----------|
| Trigonometry (full) | 10.x (new) | Geometry basics |
| Logarithms & exponentials | 6.x or 10.x | Arithmetic |
| Complex numbers | 6.x or 10.x | Algebra |
| Sequences and series | 6.x | Algebra |
| Advanced modular arithmetic (CRT, Fermat, Euler, mod exp) | 7.x | Basic mod |
| Vieta's formulas / Newton's identities | 6.x | Polynomials |
| Polynomial division (long, synthetic) | 6.x | Polynomials |
| Circle geometry (inscribed angles, power of point) | 9.x | Geometry |
| Coordinate geometry (full: lines, circles, distance) | 9.x | Distance/slope |
| Counting (stars&bars, casework, derangements, PIE full) | 8.x | Basic counting |
| Floor/ceiling functions | 6.x | Algebra |
| Base conversion / digit problems | 7.x | Mod arithmetic |
| Conic sections | 10.x | Coordinate geo |

### Phase 4: AIME-Level Completion (Tier 1-2)

| Topic | Tier |
|-------|------|
| Linear Diophantine equations | 1 |
| Cyclic quadrilaterals / Ptolemy's theorem | 2 |
| Triangle theorems (Ceva, Menelaus, Stewart, Heron) | 2 |
| Graph theory basics | 1-2 |
| Game theory (Nim, Sprague-Grundy) | 2 |
| Functional equations (substitution templates) | 2 |
| Inequality applications (AM-GM, Cauchy-Schwarz) | 2 |
| LTE, p-adic valuations | 1 |
| Shoelace/Pick's theorem | 1 |
| Generating functions (basic) | 2 |

### Phase 5: USAMO/IMO (Tier 2-3, long-term)

- Proof technique templates (induction, contradiction patterns)
- Advanced geometry (inversion, projective, barycentric)
- Advanced inequalities (SOS, Schur, Muirhead, Karamata)
- Advanced number theory (quadratic residues, primitive roots, Pell)
- Ramsey theory, extremal graph theory
- Burnside/Polya enumeration
- Invariants and monovariants

---

## Architectural Notes

1. **All Tier 1 topics are fully algorithmic.** Every step deterministic, verified by
   Python int arithmetic or SymPy. 100K+ problems per topic. Symbolic scratchpads only.

2. **Tier 2 topics are template-driven.** Problem structure is parameterized, parameter
   selection requires care. 10K-50K problems per topic. SymPy + Z3 verification.

3. **Tier 3 topics require creative insight.** Curated real problems, proof templates,
   or hybrid approaches. Phase 4 of the training pipeline.

4. **Token budget grows with complexity.** Plan for seq_len graduation:
   - 512 (current) — arithmetic, basic algebra
   - 768 (Phase 2-3) — modular chains, polynomial manipulation, trig
   - 1024 (Phase 4+) — multi-step proofs, complex geometry

5. **V2 conversion is prerequisite.** Legacy generators lack ShapeMatrix (no commutative
   coverage), DifficultyTier (no progressive difficulty), and scratchpad quality.
   Convert before building new topics on top.

6. **~85% of competition math is reachable with Tier 1-2 synthetic generation.**
   The remaining 15% requires curated data or hybrid approaches, targeting Phase 4
   of the training pipeline (competition training as capstone).
