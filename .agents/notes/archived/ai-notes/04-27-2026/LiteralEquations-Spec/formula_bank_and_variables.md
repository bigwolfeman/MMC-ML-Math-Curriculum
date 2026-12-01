# Literal Equations Generator Spec

## Variable Pool

### Single-token Latin (52 vars)
```
a b c d e f g h i j k l m n o p q r s t u v w x y z
A B C D E F G H I J K L M N O P Q R S T U V W X Y Z
```

### Single-token Greek — VARIABLES ONLY (14 vars)
```
α β γ δ ε η ι κ λ μ ν ρ τ υ χ ω
```

### EXCLUDED — operators, notation, constants, or strong conventional meaning
```
OPERATORS/NOTATION (never use as variables):
  Σ ∑ — summation operator (teach in stage 6 series)
  ∏   — product operator (teach in stage 6)
  √   — square root operator (teach in stage 6 radicals)
  ∂   — partial derivative (later stages)
  ∇   — gradient/nabla (later stages)
  ∞   — infinity (later stages)
  ∈   — set membership (later stages)
  ∪ ∩ — set union/intersection (later stages)
  ≤ ≥ ≠ — inequality operators (stage 6 inequalities)
  ±   — plus-minus (stage 6 quadratic formula)

MATHEMATICAL CONSTANTS (teach as fixed values, not variables):
  π   — pi (3.14159...) — taught in 5.9.3
  ℯ   — Euler's number (2.71828...) U+212F — taught in 5.9 / 6.10.6
  φ   — golden ratio (1.61803...) — taught in 5.9
  g   — gravitational acceleration (9.8 m/s²) — taught in 5.9.2

STRONG CONVENTIONAL MEANING (would create interference):
  θ   — universally "angle" in trig, too locked-in
  σ   — standard deviation / summation index, too overloaded

TOKEN COST (2-token, not worth it):
  ζ ξ ψ — rarely used as variables
```

**Total: 66 single-token variable symbols.**

At generation time, pick variables randomly from the full pool. The formula bank uses conventional symbols (r for radius, F for force, etc.), but the generator should also produce **randomized-variable** versions where conventional symbols are swapped for arbitrary ones. This forces generalization — the model can't memorize "r always means radius."

---

## Formula Bank

### Geometry — Area (12 formulas)
| ID | Formula | Variables | Notes |
|----|---------|-----------|-------|
| G1 | A = lw | area, length, width | Rectangle |
| G2 | A = s² | area, side | Square |
| G3 | A = πr² | area, radius | Circle |
| G4 | A = ½bh | area, base, height | Triangle |
| G5 | A = ½(a+b)h | area, parallel sides, height | Trapezoid |
| G6 | A = ½d₁d₂ | area, diagonals | Rhombus |
| G7 | A = πab | area, semi-axes | Ellipse |
| G8 | A = ½ap | area, apothem, perimeter | Regular polygon |
| G9 | A = θr²/2 | area, angle(rad), radius | Circular sector |
| G10 | A = πr(r+l) | area, radius, slant | Cone total SA |
| G11 | A = 4πr² | area, radius | Sphere SA |
| G12 | A = 2πr(r+h) | area, radius, height | Cylinder total SA |

### Geometry — Perimeter/Circumference (5 formulas)
| ID | Formula | Variables | Notes |
|----|---------|-----------|-------|
| P1 | P = 2l + 2w | perimeter, length, width | Rectangle |
| P2 | P = 4s | perimeter, side | Square |
| P3 | C = 2πr | circumference, radius | Circle |
| P4 | C = πd | circumference, diameter | Circle alt |
| P5 | P = a + b + c | perimeter, three sides | Triangle |

### Geometry — Volume (10 formulas)
| ID | Formula | Variables | Notes |
|----|---------|-----------|-------|
| V1 | V = lwh | volume, length, width, height | Rectangular prism |
| V2 | V = s³ | volume, side | Cube |
| V3 | V = πr²h | volume, radius, height | Cylinder |
| V4 | V = ⅓πr²h | volume, radius, height | Cone |
| V5 | V = ⁴⁄₃πr³ | volume, radius | Sphere |
| V6 | V = ⅓Bh | volume, base area, height | General pyramid |
| V7 | V = Bh | volume, base area, height | General prism |
| V8 | V = ½lwh | volume, length, width, height | Triangular prism (rect base) |
| V9 | V = ⅓s²h | volume, side, height | Square pyramid |
| V10 | V = ²⁄₃πr³ | volume, radius | Hemisphere |

### Physics — Kinematics (8 formulas)
| ID | Formula | Variables | Notes |
|----|---------|-----------|-------|
| K1 | d = vt | distance, velocity, time | Uniform motion |
| K2 | v = v₀ + at | velocity, initial vel, accel, time | Linear accel |
| K3 | d = v₀t + ½at² | displacement, init vel, accel, time | Position |
| K4 | v² = v₀² + 2ad | velocity², init vel², accel, displacement | No time |
| K5 | d = ½(v₀ + v)t | displacement, velocities, time | Average velocity |
| K6 | v_avg = d/t | average velocity, distance, time | Definition |
| K7 | a = (v - v₀)/t | acceleration, velocities, time | Definition |
| K8 | h = v₀t - ½gt² | height, init vel, gravity, time | Projectile (vertical) |

### Physics — Forces & Energy (10 formulas)
| ID | Formula | Variables | Notes |
|----|---------|-----------|-------|
| F1 | F = ma | force, mass, acceleration | Newton's 2nd |
| F2 | W = Fd | work, force, distance | Work |
| F3 | KE = ½mv² | kinetic energy, mass, velocity | Kinetic |
| F4 | PE = mgh | potential energy, mass, gravity, height | Gravitational PE |
| F5 | P = W/t | power, work, time | Power |
| F6 | p = mv | momentum, mass, velocity | Momentum |
| F7 | F = kx | force, spring constant, displacement | Hooke's law |
| F8 | Fg = Gm₁m₂/r² | force, grav const, masses, distance | Gravity |
| F9 | τ = Fd | torque, force, lever arm | Torque |
| F10 | F = μN | friction, coefficient, normal force | Friction |

### Physics — Electricity & Waves (8 formulas)
| ID | Formula | Variables | Notes |
|----|---------|-----------|-------|
| E1 | V = IR | voltage, current, resistance | Ohm's law |
| E2 | P = IV | power, current, voltage | Electrical power |
| E3 | P = I²R | power, current, resistance | Power alt |
| E4 | E = qV | energy, charge, voltage | Electric PE |
| E5 | F = kq₁q₂/r² | force, charges, distance | Coulomb's law |
| E6 | v = fλ | velocity, frequency, wavelength | Wave equation |
| E7 | T = 1/f | period, frequency | Period-frequency |
| E8 | E = hf | energy, Planck's const, frequency | Photon energy |

### Physics — Thermo & Gas (5 formulas)
| ID | Formula | Variables | Notes |
|----|---------|-----------|-------|
| T1 | PV = nRT | pressure, volume, moles, gas const, temp | Ideal gas |
| T2 | Q = mcΔT | heat, mass, specific heat, temp change | Calorimetry |
| T3 | P₁V₁ = P₂V₂ | pressures, volumes | Boyle's law |
| T4 | V₁/T₁ = V₂/T₂ | volumes, temperatures | Charles's law |
| T5 | ΔS = Q/T | entropy change, heat, temperature | Entropy |

### Finance (5 formulas)
| ID | Formula | Variables | Notes |
|----|---------|-----------|-------|
| $1 | I = Prt | interest, principal, rate, time | Simple interest |
| $2 | A = P + Prt | amount, principal, rate, time | Simple amount |
| $3 | A = P(1+r)ⁿ | amount, principal, rate, periods | Compound interest |
| $4 | d = rt | distance, rate, time | Rate problems |
| $5 | P = R/i | price, revenue, interest rate | Capitalization |

### Statistics/Probability (4 formulas)
| ID | Formula | Variables | Notes |
|----|---------|-----------|-------|
| S1 | z = (x - μ)/σ | z-score, value, mean, std dev | Z-score |
| S2 | σ² = Σ(x-μ)²/N | variance, deviations, count | Variance |
| S3 | CV = σ/μ | coeff variation, std dev, mean | Relative spread |
| S4 | P = n!/((n-r)!) | permutations, total, chosen | Permutation |

### Trigonometry (6 formulas)
| ID | Formula | Variables | Notes |
|----|---------|-----------|-------|
| TR1 | sin(θ) = o/h | sine, opposite, hypotenuse | SOH |
| TR2 | cos(θ) = a/h | cosine, adjacent, hypotenuse | CAH |
| TR3 | tan(θ) = o/a | tangent, opposite, adjacent | TOA |
| TR4 | a² + b² = c² | legs, hypotenuse | Pythagorean theorem |
| TR5 | A = ½ab·sin(C) | area, sides, included angle | Triangle area |
| TR6 | a/sin(A) = b/sin(B) | sides, angles | Law of sines |

### Miscellaneous Math (6 formulas)
| ID | Formula | Variables | Notes |
|----|---------|-----------|-------|
| M1 | m = (y₂-y₁)/(x₂-x₁) | slope, coordinates | Slope formula |
| M2 | y = mx + b | y, slope, x, intercept | Slope-intercept |
| M3 | d = √((x₂-x₁)²+(y₂-y₁)²) | distance, coordinates | Distance formula |
| M4 | x = (-b ± √(b²-4ac))/2a | roots, coefficients | Quadratic formula |
| M5 | Sₙ = n(a₁+aₙ)/2 | sum, count, first, last | Arithmetic series |
| M6 | aₙ = a₁ + (n-1)d | nth term, first, count, common diff | Arithmetic sequence |

**Total: ~79 formulas** across 10 categories.

---

## Two Problem Modes

### Mode 1: Symbolic Rearrangement
```
Solve $A = πr²$ for $r$
<|S|>
<|1|> $r² = A / π$
<|2|> $r = √(A / π)$
<|/S|>
<|A|>
√(A / π)
<|/A|>
```

### Mode 2: Numeric Substitution
```
$A = πr²$, $π = 3.14$, $r = 5$. Find $A$.
<|S|>
<|1|> $r² = 25$
<|2|> $A = 3.14 × 25$
<|3|> $A = 78.5$
<|/S|>
<|A|>
78.5
<|/A|>
```

### Mode 3: Mixed (numeric with symbolic solve)
```
$V = πr²h$, $V = 314$, $π = 3.14$, $h = 10$. Find $r$.
<|S|>
<|1|> $πr²h = 314$
<|2|> $r² = 314 / (3.14 × 10)$
<|3|> $r² = 314 / 31.4$
<|4|> $r² = 10$
<|5|> $r = √10$
<|/S|>
<|A|>
√10
<|/A|>
```

---

## Variable Randomization Strategy

Each formula can be "re-skinned" with random variable names:
- `A = πr²` → `γ = πα²` (solve for α)
- `F = ma` → `Q = xβ` (solve for x)
- Constants like π stay as π. Everything else is randomized.
- No two variables in the same problem share a symbol.
- Pick from full pool (72 single-token + 3 two-token).

This means each of the 79 formulas generates hundreds of unique problems per variable assignment × per solve target × per difficulty tier.

---

## Stage Progression (integrated with existing 5.8.x plan)

### Within Stage 5 (pre-algebra level):
Formulas with ≤ 2 operations to isolate, no exponents/roots.
- G1, G2, P1-P5, K1, K6, K7, F1, F2, F5, F6, F9, F10, E1, E2, E7, $1, $4

### Within Stage 6 (algebra level):
Formulas requiring exponents, roots, distribution, or 3+ steps.
- G3-G12, V1-V10, K2-K5, K8, F3-F4, F7-F8, E3-E8, T1-T5, $2-$3, S1-S4, TR1-TR6, M1-M6
